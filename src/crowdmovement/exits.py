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


def exit_direction(person: Person, layout: Layout) -> Vec:
    """To the nearest point of the door the body fits through, nowhere if there is no door."""
    if not layout.doors:
        return (0.0, 0.0)
    door = nearest_edge(person.position, layout.doors)
    target = closest_point_inset(person.position, door, person.radius)
    to_target = sub(target, person.position)
    return scale(1 / norm(to_target), to_target)


def has_left(person: Person, layout: Layout) -> bool:
    """Whether the person has crossed a door, out of the room or into an obstacle."""
    position = person.position
    out_of_room = any(signed_distance(position, door) <= 0 for door in layout.room.doors)
    in_obstacle = any(
        is_point_in_polygon(position, obstacle) for obstacle in layout.obstacles if obstacle.doors
    )
    return out_of_room or in_obstacle
