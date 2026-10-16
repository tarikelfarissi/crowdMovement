from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Push
from crowdmovement.geometry import (
    Edge,
    Vec,
    add,
    closest_point,
    closest_point_inset,
    dot,
    norm,
    scale,
    signed_distance,
    squared_distance,
    sub,
)
from crowdmovement.person import Person


def closest_door(position: Vec) -> Edge:
    return min(
        layout.doors, key=lambda door: squared_distance(position, closest_point(position, door))
    )


def along_wall(position: Vec, wish: Vec, push: Push) -> Vec:
    """Along the wall, on the side the wish leans to; toward the nearer end when it is straight in.

    Both ends as far: toward the start of the wall.
    """
    along = (-push.direction[1], push.direction[0])
    lean = dot(wish, along)
    if lean == 0:
        nearer_end = min(
            push.wall.start, push.wall.end, key=lambda end: squared_distance(position, end)
        )
        lean = dot(sub(nearer_end, position), along)
    return along if lean >= 0 else scale(-1, along)


def exit_direction(person: Person, door: Edge, pushes: list[Push]) -> Vec:
    """Toward the closest point of the door the body fits through, or along a wall in the way.

    Straight on once past the door, whatever the pushes.
    """
    if signed_distance(person.position, door) <= 0:
        return scale(-1, door.normal)
    target = closest_point_inset(person.position, door, person.radius)
    to_target = sub(target, person.position)
    direction = scale(1 / norm(to_target), to_target)
    for push in pushes:
        if dot(direction, push.direction) < 0:
            direction = along_wall(person.position, direction, push)
    return direction


def walk_to_exit(person: Person, pushes: list[Push]) -> None:
    """Accelerate toward the desired exit velocity, given the wall pushes of this step."""
    door = closest_door(person.position)
    desired = scale(params.desired_speed, exit_direction(person, door, pushes))
    acceleration = scale(
        params.max_acceleration / params.desired_speed, sub(desired, person.velocity)
    )
    magnitude = norm(acceleration)
    if magnitude > params.max_acceleration:
        acceleration = scale(params.max_acceleration / magnitude, acceleration)
    person.velocity = add(person.velocity, scale(params.dt, acceleration))
