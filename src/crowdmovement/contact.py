from dataclasses import dataclass
from itertools import combinations

from crowdmovement import parameters as params
from crowdmovement.geometry import (
    Edge,
    Polygon,
    Vec,
    closest_point,
    distance,
    dot,
    is_point_in_polygon,
    scale,
    signed_distance,
    squared_distance,
    sub,
)
from crowdmovement.person import Person


@dataclass
class Contact:
    """A body pressed: how hard and where it stands."""

    force: Vec
    point: Vec


@dataclass(frozen=True)
class Push:
    """A wall pushing a body."""

    direction: Vec
    wall: Edge
    contact: Contact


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
    # Scaled by the reduced mass so the gap between the discs follows the spring-damper law
    reduced_mass = person.mass * other.mass / (person.mass + other.mass)
    # People push each other, never pull
    magnitude = reduced_mass * max(
        0.0, params.contact_stiffness * overlap + params.contact_damping * approach_speed
    )
    return scale(magnitude, direction)


def push_people(people: list[Person]) -> list[Contact]:
    """Apply every contact of this step and return them, one per pressed person."""
    pairs = [
        (person, other) for person, other in combinations(people, 2) if in_contact(person, other)
    ]
    forces = [force_between(person, other) for person, other in pairs]
    contacts: list[Contact] = []
    for (person, other), force in zip(pairs, forces, strict=True):
        on_person = scale(-1, force)
        person.apply_force(on_person)
        other.apply_force(force)
        contacts += [Contact(on_person, person.position), Contact(force, other.position)]
    return contacts


def contact_point(person: Person, wall: Edge) -> Vec | None:
    """Where the body overlaps the wall, if it does."""
    # The wall is never closer than its line
    if abs(signed_distance(person.position, wall)) >= person.radius:
        return None
    closest = closest_point(person.position, wall)
    if squared_distance(person.position, closest) >= person.radius * person.radius:
        return None
    return closest


def overlaps_obstacle(person: Person, obstacle: Polygon) -> bool:
    """Whether the body touches the obstacle or stands inside it."""
    if is_point_in_polygon(person.position, obstacle):
        return True
    return any(contact_point(person, wall) is not None for wall in obstacle.walls)


def push_off_walls(person: Person, polygon: Polygon) -> list[Push]:
    """Spring-damper push off every wall the body overlaps, away from its closest point.

    Two walls meeting at a corner share their closest point: that is one contact, not two.
    """
    contacts: list[Vec] = []
    pushes: list[Push] = []
    for wall in polygon.walls:
        closest = contact_point(person, wall)
        if closest is None or closest in contacts:
            continue
        contacts.append(closest)
        dist = distance(person.position, closest)
        overlap = person.radius - dist
        # A center on the wall has no direction to push along: the normal points to the people
        direction = scale(1 / dist, sub(person.position, closest)) if dist > 0 else wall.normal
        approach_speed = -dot(person.velocity, direction)
        # A wall pushes, never pulls
        magnitude = person.mass * max(
            0.0, params.wall_stiffness * overlap + params.wall_damping * approach_speed
        )
        force = scale(magnitude, direction)
        person.apply_force(force)
        pushes.append(Push(direction, wall, Contact(force, person.position)))
    return pushes
