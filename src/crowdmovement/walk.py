from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.geometry import (
    Edge,
    Vec,
    add,
    closest_point,
    closest_point_inset,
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


def exit_direction(person: Person) -> Vec:
    """To the nearest point of the door the body fits through, or straight out once past it."""
    door = closest_door(person.position)
    if signed_distance(person.position, door) <= 0:
        return scale(-1, door.normal)
    target = closest_point_inset(person.position, door, person.radius)
    to_target = sub(target, person.position)
    return scale(1 / norm(to_target), to_target)


def accelerate(person: Person, wish: Vec) -> None:
    """Speed up toward the desired speed in the wish's direction, within the max acceleration."""
    desired = scale(params.desired_speed, wish)
    acceleration = scale(
        params.max_acceleration / params.desired_speed, sub(desired, person.velocity)
    )
    magnitude = norm(acceleration)
    if magnitude > params.max_acceleration:
        acceleration = scale(params.max_acceleration / magnitude, acceleration)
    person.velocity = add(person.velocity, scale(params.dt, acceleration))
