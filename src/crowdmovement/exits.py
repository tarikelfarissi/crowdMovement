from crowdmovement.geometry import (
    closest_point_inset,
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
    return closest_point_inset(person.position, door, person.radius)


def exit_direction(person: Person, layout: Layout) -> complex:
    """To the nearest point of the door the body fits through, nowhere if there is no door."""
    if not layout.doors:
        return 0j
    to_target = exit_target(person, layout) - person.position
    return to_target / abs(to_target)


def has_left(person: Person, layout: Layout) -> bool:
    """Whether the person has crossed a door, out of the room or into an obstacle."""
    position = person.position
    out_of_room = any(signed_distance(position, door) <= 0 for door in layout.room.doors)
    in_obstacle = any(
        is_point_in_polygon(position, obstacle) for obstacle in layout.obstacles if obstacle.doors
    )
    return out_of_room or in_obstacle
