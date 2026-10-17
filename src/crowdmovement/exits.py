from crowdmovement import parameters as params
from crowdmovement.geometry import (
    Edge,
    Vec,
    closest_point_inset,
    nearest_edge,
    norm,
    scale,
    signed_distance,
    sub,
)
from crowdmovement.person import Person


def exit_direction(person: Person, doors: list[Edge]) -> Vec:
    """To the nearest point of the door the body fits through, straight out once past it,
    nowhere if there is no door.
    """
    if not doors:
        return (0.0, 0.0)
    door = nearest_edge(person.position, doors)
    if signed_distance(person.position, door) <= 0:
        return scale(-1, door.normal)
    target = closest_point_inset(person.position, door, person.radius)
    to_target = sub(target, person.position)
    return scale(1 / norm(to_target), to_target)


def has_left(person: Person, doors: list[Edge]) -> bool:
    """Whether the person is far enough past a door to count as outside."""
    return any(signed_distance(person.position, door) <= -params.distance_outside for door in doors)
