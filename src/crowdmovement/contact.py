from collections.abc import Callable
from itertools import combinations
from math import sqrt

from crowdmovement.geometry import (
    Edge,
    Polygon,
    Vec,
    closest_point,
    distance,
    dot,
    norm,
    scale,
    signed_distance,
    squared_distance,
    sub,
)
from crowdmovement.person import Person

type Recorder = Callable[[Vec, Vec, float], None]

CONTACT_STIFFNESS = 120_000  # kg/s²
CONTACT_DAMPING_RATIO = 0.358  # of critical damping: two mean people bounce at 0.4
CONTACT_DAMPING = 2 * CONTACT_DAMPING_RATIO * sqrt(CONTACT_STIFFNESS * Person.MASS_MEAN / 2)  # kg/s
# against a wall : a person alone deforms (not two)
WALL_STIFFNESS = 2 * CONTACT_STIFFNESS
WALL_DAMPING = 2 * CONTACT_DAMPING


def in_contact(person: Person, other: Person) -> bool:
    reach = person.radius + other.radius
    return squared_distance(person.position, other.position) < reach * reach


def is_inside(person: Person, room: Polygon) -> bool:
    """Whether the whole body stands inside the room."""
    position = person.position
    return all(
        signed_distance(position, edge) >= person.radius for edge in (*room.walls, *room.doors)
    )


def overlaps(person: Person, obstacle: Polygon) -> bool:
    """Whether the body touches the obstacle or stands inside it."""
    position = person.position
    edges = [*obstacle.walls, *obstacle.doors]
    if all(signed_distance(position, edge) <= 0 for edge in edges):
        return True
    reach = person.radius * person.radius
    return any(squared_distance(position, closest_point(position, edge)) < reach for edge in edges)


def spring_dashpot(
    overlap: float, approach_speed: float, stiffness: float, damping: float
) -> float:
    """Linear spring-dashpot force, which pushes and never pulls."""
    return max(0.0, stiffness * overlap + damping * approach_speed)


def force_between(person: Person, other: Person) -> Vec:
    """Spring-dashpot force between two touching people"""
    dist = distance(person.position, other.position)
    overlap = person.radius + other.radius - dist
    # Superposed people have no direction between them: push along x
    direction = scale(1 / dist, sub(other.position, person.position)) if dist > 0 else (1.0, 0.0)
    approach_speed = dot(sub(person.velocity, other.velocity), direction)
    push = spring_dashpot(overlap, approach_speed, CONTACT_STIFFNESS, CONTACT_DAMPING)
    return scale(push, direction)


def push_people(people: list[Person], dt: float, record: Recorder) -> None:
    """Apply every contact of this step and record the force on each person."""
    pairs = [
        (person, other) for person, other in combinations(people, 2) if in_contact(person, other)
    ]
    pushes = [force_between(person, other) for person, other in pairs]
    for (person, other), push in zip(pairs, pushes, strict=True):
        pushback = scale(-1, push)
        person.get_pushed(pushback, dt)
        other.get_pushed(push, dt)
        record(person.position, pushback, dt)
        record(other.position, push, dt)


def along_wall(wish: Vec, wall: Edge, target: Vec) -> Vec:
    """The wish turned along the wall, toward its end nearer the target."""
    along = scale(1 / norm(wall.span), wall.span)
    if squared_distance(target, wall.start) < squared_distance(target, wall.end):
        along = scale(-1, along)
    return scale(norm(wish), along)


def nearest_wall(person: Person, polygons: list[Polygon]) -> Edge | None:
    """The nearest wall of the polygons the body touches from the front, if any."""
    nearest = None
    nearest_squared = person.radius * person.radius
    for polygon in polygons:
        for wall in polygon.walls:
            line = signed_distance(person.position, wall)
            # The wall is never closer than its line
            if line <= 0 or line * line >= nearest_squared:
                continue
            squared = squared_distance(person.position, closest_point(person.position, wall))
            if squared < nearest_squared:
                nearest, nearest_squared = wall, squared
    return nearest


def push_off_walls(
    person: Person, polygons: list[Polygon], dt: float, record: Recorder
) -> Edge | None:
    """Push the body away from the nearest wall it touches, and return that wall."""
    wall = nearest_wall(person, polygons)
    if wall is None:
        return None
    closest = closest_point(person.position, wall)
    dist = distance(person.position, closest)
    overlap = person.radius - dist
    direction = scale(1 / dist, sub(person.position, closest)) if dist > 0 else wall.normal
    approach_speed = -dot(person.velocity, direction)
    push = spring_dashpot(overlap, approach_speed, WALL_STIFFNESS, WALL_DAMPING)
    force = scale(push, direction)
    person.get_pushed(force, dt)
    record(person.position, force, dt)
    return wall
