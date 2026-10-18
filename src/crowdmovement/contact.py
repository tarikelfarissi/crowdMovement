from collections.abc import Callable
from itertools import combinations

from crowdmovement import parameters as params
from crowdmovement.geometry import (
    Edge,
    Polygon,
    Vec,
    closest_point,
    distance,
    dot,
    scale,
    signed_distance,
    squared_distance,
    sub,
)
from crowdmovement.person import Person

type Recorder = Callable[[Vec, Vec], None]


def in_contact(person: Person, other: Person) -> bool:
    reach = person.radius + other.radius
    return squared_distance(person.position, other.position) < reach * reach


def spring_dashpot(
    overlap: float, approach_speed: float, stiffness: float, damping: float
) -> float:
    """Linear spring-dashpot force"""
    return stiffness * overlap + damping * approach_speed


def force_between(person: Person, other: Person) -> Vec:
    """Spring-dashpot force between two touching people"""
    dist = distance(person.position, other.position)
    overlap = person.radius + other.radius - dist
    # Superposed people have no direction between them: push along x
    direction = scale(1 / dist, sub(other.position, person.position)) if dist > 0 else (1.0, 0.0)
    approach_speed = dot(sub(person.velocity, other.velocity), direction)
    push = spring_dashpot(overlap, approach_speed, params.contact_stiffness, params.contact_damping)
    return scale(push, direction)


def push_people(people: list[Person], record: Recorder) -> None:
    """Apply every contact of this step and record the force on each person."""
    pairs = [
        (person, other) for person, other in combinations(people, 2) if in_contact(person, other)
    ]
    pushes = [force_between(person, other) for person, other in pairs]
    for (person, other), push in zip(pairs, pushes, strict=True):
        pushback = scale(-1, push)
        person.get_pushed(pushback)
        other.get_pushed(push)
        record(person.position, pushback)
        record(other.position, push)


def along_wall(position: Vec, wish: Vec, push: Vec, wall: Edge) -> Vec:
    """Which way to slide along the wall: where the wish leans, else to the nearer end, else to the start."""
    along = (-push[1], push[0])
    lean = dot(wish, along)
    if lean == 0:
        nearer_end = min(wall.start, wall.end, key=lambda end: squared_distance(position, end))
        lean = dot(sub(nearer_end, position), along)
    return along if lean >= 0 else scale(-1, along)


def nearest_wall(person: Person, polygons: list[Polygon]) -> Edge | None:
    """The nearest wall of the polygons touching the body, if any."""
    nearest = None
    nearest_squared = person.radius * person.radius
    for polygon in polygons:
        for wall in polygon.walls:
            line = signed_distance(person.position, wall)
            # The wall is never closer than its line
            if line * line >= nearest_squared:
                continue
            squared = squared_distance(person.position, closest_point(person.position, wall))
            if squared < nearest_squared:
                nearest, nearest_squared = wall, squared
    return nearest


def push_off_walls(person: Person, polygons: list[Polygon], record: Recorder, wish: Vec) -> Vec:
    """Push the body away from the nearest wall it touches, and turn its wish along that wall."""
    wall = nearest_wall(person, polygons)
    if wall is None:
        return wish
    closest = closest_point(person.position, wall)
    dist = distance(person.position, closest)
    overlap = person.radius - dist
    direction = scale(1 / dist, sub(person.position, closest)) if dist > 0 else wall.normal
    approach_speed = -dot(person.velocity, direction)
    push = spring_dashpot(overlap, approach_speed, params.wall_stiffness, params.wall_damping)
    force = scale(push, direction)
    person.get_pushed(force)
    record(person.position, force)
    if dot(wish, direction) < 0:
        return along_wall(person.position, wish, direction, wall)
    return wish
