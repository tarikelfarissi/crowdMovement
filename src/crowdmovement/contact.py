from collections.abc import Callable, Iterator
from dataclasses import dataclass
from itertools import combinations, product
from math import ceil, floor, sqrt
from typing import Self

from crowdmovement.geometry import Edge, Polygon, closest_point, distance, signed_distance
from crowdmovement.layout import Layout
from crowdmovement.person import Person

type Recorder = Callable[[complex, complex, float], None]

CONTACT_STIFFNESS = 120_000  # kg/s²
CONTACT_DAMPING_RATIO = 0.358  # of critical damping: two mean people bounce at 0.4
CONTACT_DAMPING = 2 * CONTACT_DAMPING_RATIO * sqrt(CONTACT_STIFFNESS * Person.MASS_MEAN / 2)  # kg/s
# against a wall : a person alone deforms (not two)
WALL_STIFFNESS = 2 * CONTACT_STIFFNESS
WALL_DAMPING = 2 * CONTACT_DAMPING
FORWARD_NEIGHBOURS = ((1, 0), (-1, 1), (0, 1), (1, 1))
WIDEST_BODY = 2 * (Person.RADIUS_MEAN + Person.RADIUS_SPREAD)  # m, across the widest drawn body


def ignore(point: complex, force: complex, dt: float) -> None:
    """Record nothing."""


def is_inside(person: Person, room: Polygon) -> bool:
    """Whether the whole body stands inside the room."""
    position = person.position
    return all(signed_distance(position, edge) >= person.radius for edge in room.edges)


def overlaps(person: Person, obstacle: Polygon) -> bool:
    """Whether the body touches the obstacle or stands inside it."""
    position = person.position
    edges = obstacle.edges
    if all(signed_distance(position, edge) <= 0 for edge in edges):
        return True
    return any(distance(position, edge) < person.radius for edge in edges)


def in_contact(person: Person, other: Person) -> bool:
    """Whether the two bodies touch."""
    return abs(person.position - other.position) < person.radius + other.radius


def spring_dashpot(
    overlap: float, approach_speed: float, stiffness: float, damping: float
) -> float:
    """Linear spring-dashpot force, which pushes and never pulls."""
    return max(0.0, stiffness * overlap + damping * approach_speed)


def force_between(person: Person, other: Person) -> complex:
    """Spring-dashpot force between two touching people"""
    gap = other.position - person.position
    dist = abs(gap)
    overlap = person.radius + other.radius - dist
    # Superposed people have no direction between them: push along x
    direction = gap / dist if dist > 0 else 1 + 0j
    approach_speed = ((person.velocity - other.velocity) / direction).real
    push = spring_dashpot(overlap, approach_speed, CONTACT_STIFFNESS, CONTACT_DAMPING)
    return push * direction


def push_people(people: list[Person], dt: float, record: Recorder) -> None:
    """Apply every contact of this step and record the force on each person."""
    pairs = _touching_pairs(people)
    pushes = [force_between(person, other) for person, other in pairs]
    for (person, other), push in zip(pairs, pushes, strict=True):
        person.get_pushed(-push, dt)
        other.get_pushed(push, dt)
        record(person.position, -push, dt)
        record(other.position, push, dt)


def _touching_pairs(people: list[Person]) -> list[tuple[Person, Person]]:
    """Every pair of people in contact, once."""
    if not people:
        return []
    grid = PeopleGrid.of(people, 2 * max(person.radius for person in people))
    return [
        (person, other)
        for person, other in grid.neighbour_pairs()
        if abs(person.position - other.position) < person.radius + other.radius
    ]


def along_wall(wish: complex, wall: Edge, target: complex) -> complex:
    """The wish turned along the wall, toward its end nearer the target."""
    along = ((target - wall.start) / wall.direction).real
    heading = wall.direction if along >= wall.length / 2 else -wall.direction
    return abs(wish) * heading


def nearest_wall(person: Person, walls: list[Edge]) -> Edge | None:
    """The nearest of the walls the body touches from the front, if any."""
    position = person.position
    nearest = None
    nearest_distance = person.radius
    for wall in walls:
        # The body as the wall sees it: real along the wall, imaginary to its left
        seen = (position - wall.start) / wall.direction
        line = -seen.imag
        # The wall is never closer than its line
        if line <= 0 or line >= nearest_distance:
            continue
        along = min(wall.length, max(0.0, seen.real))
        dist = abs(seen - along)
        if dist < nearest_distance:
            nearest, nearest_distance = wall, dist
    return nearest


def push_off_walls(person: Person, walls: list[Edge], dt: float, record: Recorder) -> Edge | None:
    """Push the body away from the nearest wall it touches, and return that wall."""
    wall = nearest_wall(person, walls)
    if wall is None:
        return None
    away = person.position - closest_point(person.position, wall)
    dist = abs(away)
    overlap = person.radius - dist
    direction = away / dist if dist > 0 else wall.normal
    approach_speed = -(person.velocity / direction).real
    push = spring_dashpot(overlap, approach_speed, WALL_STIFFNESS, WALL_DAMPING)
    force = push * direction
    person.get_pushed(force, dt)
    record(person.position, force, dt)
    return wall


@dataclass(slots=True)
class PeopleGrid:
    """People sorted into squares, so that a body checks only the people nearby.

    The squares must be as wide as the widest contact: two people in contact
    then share a square or stand in neighbouring ones.
    """

    size: float  # m, side of a square
    by_square: dict[tuple[int, int], list[Person]]

    @classmethod
    def of(cls, people: list[Person], size: float) -> Self:
        grid = cls(size, {})
        grid.refill(people)
        return grid

    def refill(self, people: list[Person]) -> None:
        """Empty the squares, then sort these people into them."""
        size, by_square = self.size, self.by_square
        by_square.clear()
        for person in people:
            position = person.position
            square = floor(position.real / size), floor(position.imag / size)
            by_square.setdefault(square, []).append(person)

    def add(self, person: Person) -> None:
        self.by_square.setdefault(self._square(person), []).append(person)

    def near(self, person: Person) -> Iterator[Person]:
        """The people of the body's square and of the eight around it, the body too if it is in the grid."""
        column, row = self._square(person)
        for d_column, d_row in product((-1, 0, 1), repeat=2):
            yield from self.by_square.get((column + d_column, row + d_row), ())

    def neighbour_pairs(self) -> Iterator[tuple[Person, Person]]:
        """Every pair of people in the same square or in neighbouring squares, once."""
        for (column, row), here in self.by_square.items():
            if len(here) > 1:
                yield from combinations(here, 2)
            for d_column, d_row in FORWARD_NEIGHBOURS:
                if there := self.by_square.get((column + d_column, row + d_row)):
                    yield from product(here, there)

    def _square(self, person: Person) -> tuple[int, int]:
        position = person.position
        return floor(position.real / self.size), floor(position.imag / self.size)


@dataclass(frozen=True, slots=True)
class WallGrid:
    """The walls near each square of the room, so that a body checks only those."""

    walls: list[Edge]
    size: float  # m, side of a square: the widest drawn body
    by_square: dict[tuple[int, int], list[Edge]]

    @classmethod
    def of(cls, layout: Layout) -> Self:
        """For each square, the walls a body no wider than a drawn one could touch from it."""
        size = WIDEST_BODY
        # Every point of a square lies within half a diagonal of its centre
        reach = WIDEST_BODY / 2 + size / sqrt(2)
        by_square: dict[tuple[int, int], list[Edge]] = {}
        for column in range(ceil(layout.width / size)):
            for row in range(ceil(layout.height / size)):
                centre = complex(column + 0.5, row + 0.5) * size
                # Kept in layout order: of two walls as near, the body leans on the first
                by_square[column, row] = [
                    wall for wall in layout.walls if distance(centre, wall) <= reach
                ]
        return cls(layout.walls, size, by_square)

    def near(self, person: Person) -> list[Edge]:
        """The walls the body could touch: all of them if it is out of the layout's bounding box."""
        position = person.position
        square = floor(position.real / self.size), floor(position.imag / self.size)
        return self.by_square.get(square, self.walls)
