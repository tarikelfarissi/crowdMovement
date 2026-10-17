from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.geometry import (
    Edge,
    Vec,
    closest_point,
    closest_point_inset,
    norm,
    scale,
    signed_distance,
    squared_distance,
    sub,
)
from crowdmovement.person import Person


def _closest_door(position: Vec) -> Edge:
    return min(
        layout.doors, key=lambda door: squared_distance(position, closest_point(position, door))
    )


def exit_direction(person: Person) -> Vec:
    """To the nearest point of the door the body fits through, straight out once past it,
    nowhere if the room has no door.
    """
    if not layout.doors:
        return (0.0, 0.0)
    door = _closest_door(person.position)
    if signed_distance(person.position, door) <= 0:
        return scale(-1, door.normal)
    target = closest_point_inset(person.position, door, person.radius)
    to_target = sub(target, person.position)
    return scale(1 / norm(to_target), to_target)


def has_left(person: Person) -> bool:
    """Whether the person is far enough past a door to count as outside."""
    return any(
        signed_distance(person.position, door) <= -params.distance_outside for door in layout.doors
    )
