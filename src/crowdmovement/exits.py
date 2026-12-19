from crowdmovement.geometry import (
    closest_point,
    is_point_in_polygon,
    nearest_edge,
    signed_distance,
)
from crowdmovement.layout import Layout
from crowdmovement.person import Person


def exit_target(person: Person, layout: Layout) -> complex:
    """The nearest point of the door the body fits through, where it stands if there is no door."""
    if not layout.doors:
        return person.position
    door = nearest_edge(person.position, layout.doors)
    return closest_point(person.position, door, person.radius)


def exit_direction(person: Person, layout: Layout) -> complex:
    """To the nearest point of the door the body fits through, nowhere if there is no door."""
    if not layout.doors:
        return 0j
    to_target = exit_target(person, layout) - person.position
    return to_target / abs(to_target)


def has_left(person: Person, layout: Layout) -> bool:
    """Whether the person has crossed a door, out of the room or into an obstacle."""
    position = person.position
    for door in layout.room.doors:
        if signed_distance(position, door) <= 0:
            return True
    for obstacle in layout.obstacles:
        if obstacle.doors and is_point_in_polygon(position, obstacle):
            return True
    return False
