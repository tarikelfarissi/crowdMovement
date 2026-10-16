from dataclasses import dataclass

from crowdmovement import parameters as params
from crowdmovement.contact import Contact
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


@dataclass(frozen=True)
class Push:
    """A wall pushing a body: the unit direction of the push, the wall and their contact."""

    direction: Vec
    wall: Edge
    contact: Contact


def contact_point(person: Person, wall: Edge) -> Vec | None:
    """The closest point of the wall when the body overlaps it."""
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
        pushes.append(Push(direction, wall, Contact(force, closest)))
    return pushes
