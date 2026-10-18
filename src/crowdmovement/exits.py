from crowdmovement.geometry import (
    Vec,
    closest_point_inset,
    is_point_in_polygon,
    nearest_edge,
    norm,
    scale,
    signed_distance,
    sub,
)
from crowdmovement.layout import Layout
from crowdmovement.person import Person


def exit_target(person: Person, layout: Layout) -> Vec:
    """The nearest point of the door the body fits through, where it stands if there is no door."""
    if not layout.doors:
        return person.position
    door = nearest_edge(person.position, layout.doors)
    return closest_point_inset(person.position, door, person.radius)


def exit_direction(person: Person, layout: Layout) -> Vec:
    """To the nearest point of the door the body fits through, nowhere if there is no door."""
    if not layout.doors:
        return (0.0, 0.0)
    to_target = sub(exit_target(person, layout), person.position)
    return scale(1 / norm(to_target), to_target)


def has_left(person: Person, layout: Layout) -> bool:
    """Whether the person has crossed a door, out of the room or into an obstacle."""
    position = person.position
    out_of_room = any(signed_distance(position, door) <= 0 for door in layout.room.doors)
    in_obstacle = any(
        is_point_in_polygon(position, obstacle) for obstacle in layout.obstacles if obstacle.doors
    )
    return out_of_room or in_obstacle
