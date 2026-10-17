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


def force_between(person: Person, other: Person) -> Vec:
    """Spring-damper force between two touching people, pushing other away."""
    dist = distance(person.position, other.position)
    overlap = person.radius + other.radius - dist
    # Superposed people have no direction between them: push along x
    direction = scale(1 / dist, sub(other.position, person.position)) if dist > 0 else (1.0, 0.0)
    approach_speed = dot(sub(person.velocity, other.velocity), direction)
    reduced_mass = person.mass * other.mass / (person.mass + other.mass)
    magnitude = reduced_mass * max(
        0.0, params.contact_stiffness * overlap + params.contact_damping * approach_speed
    )
    return scale(magnitude, direction)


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


def contact_point(person: Person, wall: Edge) -> Vec | None:
    """Where the body overlaps the wall, if it does."""
    # The wall is never closer than its line
    if abs(signed_distance(person.position, wall)) >= person.radius:
        return None
    closest = closest_point(person.position, wall)
    if squared_distance(person.position, closest) >= person.radius * person.radius:
        return None
    return closest


def along_wall(position: Vec, wish: Vec, push: Vec, wall: Edge) -> Vec:
    """Which way to slide along the wall: where the wish leans, else to the nearer end, else to the start."""
    along = (-push[1], push[0])
    lean = dot(wish, along)
    if lean == 0:
        nearer_end = min(wall.start, wall.end, key=lambda end: squared_distance(position, end))
        lean = dot(sub(nearer_end, position), along)
    return along if lean >= 0 else scale(-1, along)


def _nearest_wall(person: Person, polygon: Polygon) -> Edge | None:
    """The nearest wall touching the body, if any."""
    nearest = None
    nearest_squared = person.radius * person.radius
    for wall in polygon.walls:
        line = signed_distance(person.position, wall)
        # The wall is never closer than its line
        if line * line >= nearest_squared:
            continue
        squared = squared_distance(person.position, closest_point(person.position, wall))
        if squared < nearest_squared:
            nearest, nearest_squared = wall, squared
    return nearest


def push_off_polygon(person: Person, polygon: Polygon, record: Recorder, wish: Vec) -> Vec:
    """Push the body back from the polygon, and turn its wish along the wall it walks into."""
    wall = _nearest_wall(person, polygon)
    if wall is None:
        return wish
    closest = closest_point(person.position, wall)
    dist = distance(person.position, closest)
    overlap = person.radius - dist
    direction = scale(1 / dist, sub(person.position, closest)) if dist > 0 else wall.normal
    approach_speed = -dot(person.velocity, direction)
    magnitude = person.mass * max(
        0.0, params.contact_stiffness * overlap + params.contact_damping * approach_speed
    )
    force = scale(magnitude, direction)
    person.get_pushed(force)
    record(person.position, force)
    if dot(wish, direction) < 0:
        return along_wall(person.position, wish, direction, wall)
    return wish
