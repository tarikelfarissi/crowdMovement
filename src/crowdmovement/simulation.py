from dataclasses import dataclass
from itertools import combinations
from math import cos, sin, sqrt

from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import (
    Polygon,
    Segment,
    Vec,
    add,
    angle,
    distance,
    distance_to_line,
    dot,
    normal_vector,
    project_point,
    project_scalar,
    reflect,
    scale,
    segment_length,
    sub,
)
from crowdmovement.person import Person

# Works with any polygon


def is_point_in_polygon(pt: Vec, polygon: Polygon) -> bool:
    x, y = pt
    n = len(polygon)
    crossings_v = 0
    crossings_h = 0
    normals = [normal_vector(polygon[i]) for i in range(n)]
    for i in range(n):
        pt0 = (x, -params.ray_offset)
        pt1 = (x, y)
        # opposite signs: the ray crosses this edge
        if (
            dot(sub(pt0, project_point(pt0, polygon[i])), normals[i])
            * dot(sub(pt1, project_point(pt1, polygon[i])), normals[i])
            < 0
        ):
            crossings_v += 1
        pt0 = (-params.ray_offset, y)
        # opposite signs: the ray crosses this edge
        if (
            dot(sub(pt0, project_point(pt0, polygon[i])), normals[i])
            * dot(sub(pt1, project_point(pt1, polygon[i])), normals[i])
            < 0
        ):
            crossings_h += 1
    return crossings_v % 2 == 1 and crossings_h % 2 == 1


def is_circle_in_polygon(circle: tuple[Vec, float], polygon: Polygon) -> bool:
    center, radius = circle
    (x, y) = center
    return (
        is_point_in_polygon((x + radius, y), polygon)
        or is_point_in_polygon((x - radius, y), polygon)
        or is_point_in_polygon((x, y + radius), polygon)
        or is_point_in_polygon((x, y - radius), polygon)
        or is_point_in_polygon((x, y), polygon)
    )


def place_people() -> list[Person]:
    initial_placement: list[Person] = []
    error_count = 0
    reset_count = 0
    while reset_count <= 5 and len(initial_placement) < params.people_count:
        if error_count <= 50:
            person = Person.random(params.room_width, params.room_height)
            valid_position = True
            for other in initial_placement:
                if in_contact(person, other):
                    valid_position = False
            for polygon in params.obstacles:
                if is_circle_in_polygon((person.position, person.radius), polygon):
                    valid_position = False
                if valid_position:
                    for seg in polygon:
                        along = project_scalar(person.position, seg)
                        if (
                            distance_to_line(person.position, seg) <= person.radius
                            and along >= -1.5 * person.radius
                            and along <= 1.5 * person.radius + segment_length(seg)
                        ):
                            valid_position = False
            if valid_position:
                initial_placement.append(person)
                error_count = 0
            else:
                error_count += 1
        elif reset_count < 5:
            reset_count += 1
            error_count = 0
            initial_placement = []
        else:
            reset_count += 1
    if reset_count >= 5:
        print("Initialization succeeded : Only ", len(initial_placement), " people generated")
    else:
        print("Initialization succeeded")
    return initial_placement


def in_contact(person: Person, other: Person) -> bool:
    return distance(person.position, other.position) < person.radius + other.radius


def contact_between(person: Person, other: Person) -> Contact:
    """Spring-damper contact between two touching people."""
    dist = distance(person.position, other.position)
    overlap = person.radius + other.radius - dist
    # Superposed people have no direction between them: push along x
    direction = scale(1 / dist, sub(other.position, person.position)) if dist > 0 else (1.0, 0.0)
    approach_speed = dot(sub(person.velocity, other.velocity), direction)
    # Scaled by the reduced mass so the gap between the discs follows the spring-damper law
    reduced_mass = person.mass * other.mass / (person.mass + other.mass)
    magnitude = reduced_mass * (
        params.contact_stiffness * overlap + params.contact_damping * approach_speed
    )
    return Contact(person, other, scale(magnitude, direction))


def push_people(people: list[Person]) -> list[Contact]:
    """Apply every contact of this step and return them."""
    contacts = [
        contact_between(person, other)
        for person, other in combinations(people, 2)
        if in_contact(person, other)
    ]
    for contact in contacts:
        contact.person.velocity = sub(
            contact.person.velocity, scale(params.dt / contact.person.mass, contact.force)
        )
        contact.other.velocity = add(
            contact.other.velocity, scale(params.dt / contact.other.mass, contact.force)
        )
        contact.person.stress += params.people_stress * params.dt
        contact.other.stress += params.people_stress * params.dt
    return contacts


def bounce_off_walls(person: Person) -> None:
    (x, y) = person.position
    (v_x, v_y) = person.velocity
    radius = person.radius
    if x < radius:
        v_x = abs(v_x) * params.wall_damping
        person.stress = person.stress + params.wall_stress * person.speed()
        x = radius
    elif x > params.room_width - radius:
        v_x = -abs(v_x) * params.wall_damping
        person.stress = person.stress + params.wall_stress * person.speed()
        x = params.room_width - radius
    elif y < radius:
        v_y = abs(v_y) * params.wall_damping
        person.stress = person.stress + params.wall_stress * person.speed()
        y = radius
    elif (
        y > params.room_height - radius
        and (
            x > params.room_width / 2 + (params.exit_width - radius) / 2
            or x < params.room_width / 2 - (params.exit_width - radius) / 2
        )
        and not (y > params.room_height - radius + radius / 5)
    ):
        v_y = -abs(v_y) * params.wall_damping
        person.stress = person.stress + params.wall_stress * person.speed()
        y = params.room_height - radius
    person.velocity = (v_x, v_y)
    person.position = (x, y)


# Whether the person's current trajectory crosses the segment
def will_hit(person: Person, seg: Segment) -> bool:
    elapsed = params.dt
    hit = False
    normal = normal_vector(seg)
    signed_dists = [dot(sub(person.position, project_point(person.position, seg)), normal)]
    while elapsed < 100 * params.dt:
        next_place = add(person.position, scale(elapsed, person.velocity))
        signed_dists.append(dot(sub(next_place, project_point(next_place, seg)), normal))
        elapsed += 10 * params.dt
        if (signed_dists[-1] * signed_dists[-2] < 0) or (
            len(signed_dists) > 2
            and signed_dists[-1] * signed_dists[-3] < 0
            and signed_dists[-2] == 0
        ):
            hit = True
    return hit


def bounce_off_obstacles(person: Person) -> None:
    for polygon in params.obstacles:
        for seg in polygon:
            theta = angle(seg)
            direction: Segment = ((0, 0), (cos(theta), sin(theta)))
            along = project_scalar(person.position, seg)
            if (
                distance_to_line(person.position, seg) <= person.radius
                and along >= -person.radius / 1.3
                and along <= person.radius / 1.3 + segment_length(seg)
                and will_hit(person, seg)
            ):
                (v_x, v_y) = reflect(person.velocity, direction)
                person.velocity = (v_x, v_y)


def avoid_obstacles(person: Person) -> None:
    v_x, v_y = person.velocity
    for zone in params.left_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x - params.dodge_obstacles_force, v_y)
    for zone in params.right_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x + params.dodge_obstacles_force, v_y)


def move_people(people: list[Person]) -> tuple[list[Person], bool]:
    next_people: list[Person] = []
    anyone_remaining = False
    for person in people:
        (x, y) = person.position
        radius = person.radius
        if not (
            x <= 0
            or x >= params.room_width
            or y <= 0
            or y >= params.room_height + 2 * params.mean_diameter
        ):
            # still inside the simulated area
            (v_x, v_y) = person.velocity
            stress = person.stress
            if stress > params.max_stress:
                stress = params.max_stress
            if stress >= params.stress_decay:
                stress -= params.stress_decay
            next_people.append(
                Person((x + v_x * params.dt, y + v_y * params.dt), radius, person.velocity, stress)
            )
            anyone_remaining = True
        else:
            next_people.append(Person((x, y), radius))
            next_people[-1].is_outside = True  # left the simulated area
    return (next_people, anyone_remaining)


def walk_to_exits(people: list[Person]) -> None:
    for person in people:
        desired: Vec = (0.0, 0.0)
        for exit_x, exit_y in params.exits:
            to_exit = sub((exit_x, exit_y), person.position)
            # +1 avoids dividing by zero at the exit
            dist = distance(person.position, (exit_x, exit_y)) + 1
            desired = add(desired, scale(params.desired_speed / dist, to_exit))
        acceleration = scale(
            params.max_acceleration / params.desired_speed, sub(desired, person.velocity)
        )
        magnitude = sqrt(dot(acceleration, acceleration))
        if magnitude > params.max_acceleration:
            acceleration = scale(params.max_acceleration / magnitude, acceleration)
        person.velocity = add(person.velocity, scale(params.dt, acceleration))


@dataclass
class Simulation:
    people: list[Person]
    anyone_remaining: bool = True
    steps: int = 0

    def step(self) -> list[Contact]:
        """Advance one time step and return the contacts between people."""
        walk_to_exits(self.people)
        inside = [person for person in self.people if not person.is_outside]
        contacts = push_people(inside)
        for person in inside:
            bounce_off_walls(person)
            bounce_off_obstacles(person)
            avoid_obstacles(person)
        (self.people, self.anyone_remaining) = move_people(self.people)
        self.steps += 1
        return contacts
