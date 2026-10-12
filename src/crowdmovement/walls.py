from dataclasses import dataclass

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
    sub,
)
from crowdmovement.person import Person


@dataclass(frozen=True)
class Push:
    """A wall pushing a body: the unit direction of the push and the wall."""

    direction: Vec
    wall: Edge


def push_off_walls(person: Person, polygon: Polygon) -> list[Push]:
    """Spring-damper push off every wall the body overlaps, away from its closest point.

    Two walls meeting at a corner share their closest point: that is one contact, not two.
    """
    contacts: list[Vec] = []
    pushes: list[Push] = []
    for wall in polygon.walls:
        # The wall is never closer than its line
        if abs(signed_distance(person.position, wall)) >= person.radius:
            continue
        closest = closest_point(person.position, wall)
        dist = distance(person.position, closest)
        overlap = person.radius - dist
        if overlap <= 0 or closest in contacts:
            continue
        contacts.append(closest)
        # A center on the wall has no direction to push along: the normal points to the people
        direction = scale(1 / dist, sub(person.position, closest)) if dist > 0 else wall.normal
        approach_speed = -dot(person.velocity, direction)
        magnitude = person.mass * (
            params.wall_stiffness * overlap + params.wall_damping * approach_speed
        )
        person.apply_force(scale(magnitude, direction))
        pushes.append(Push(direction, wall))
    return pushes
