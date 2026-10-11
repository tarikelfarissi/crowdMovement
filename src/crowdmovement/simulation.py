from dataclasses import dataclass
from itertools import combinations

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import (
    Polygon,
    Vec,
    add,
    closest_point,
    distance,
    dot,
    is_point_in_polygon,
    norm,
    scale,
    sub,
)
from crowdmovement.person import Person


def is_clear(person: Person, placed: list[Person]) -> bool:
    """Whether the person overlaps nobody and keeps clear of every obstacle."""
    if any(in_contact(person, other) for other in placed):
        return False
    for polygon in layout.obstacles:
        if is_point_in_polygon(person.position, polygon):
            return False
        for wall in polygon.walls:
            if distance(person.position, closest_point(person.position, wall)) <= person.radius:
                return False
    return True


def place_people() -> list[Person]:
    initial_placement: list[Person] = []
    error_count = 0
    reset_count = 0
    while len(initial_placement) < params.people_count:
        if error_count >= params.max_placement_failures:
            if reset_count >= params.max_placement_resets:
                break
            reset_count += 1
            error_count = 0
            initial_placement = []
        person = Person.random(layout.room_width, layout.room_height)
        if is_clear(person, initial_placement):
            initial_placement.append(person)
            error_count = 0
        else:
            error_count += 1
    print(f"Initialization completed: {len(initial_placement)} people of {params.people_count}")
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
        stress = params.stress_per_force * norm(contact.force) * params.dt
        contact.person.stress += stress
        contact.other.stress += stress
    return contacts


def push_off_walls(person: Person, polygon: Polygon) -> None:
    """Spring-damper push off every wall the body overlaps, away from its closest point.

    Two walls meeting at a corner share their closest point: that is one contact, not two.
    """
    contacts: list[Vec] = []
    for wall in polygon.walls:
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
        force = scale(magnitude, direction)
        person.velocity = add(person.velocity, scale(params.dt / person.mass, force))
        person.stress += params.stress_per_force * norm(force) * params.dt


def avoid_obstacles(person: Person) -> None:
    v_x, v_y = person.velocity
    for zone in layout.left_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x - params.dodge_obstacles_force, v_y)
    for zone in layout.right_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x + params.dodge_obstacles_force, v_y)


def move_people(people: list[Person]) -> list[Person]:
    """Advance everyone by one step and drop those who left the simulated area."""
    next_people: list[Person] = []
    for person in people:
        (x, y) = person.position
        if (
            x <= 0
            or x >= layout.room_width
            or y <= 0
            or y >= layout.room_height + 2 * params.mean_diameter
        ):
            continue
        (v_x, v_y) = person.velocity
        stress = max(0, min(person.stress - params.stress_decay * params.dt, params.max_stress))
        next_people.append(
            Person(
                (x + v_x * params.dt, y + v_y * params.dt), person.radius, person.velocity, stress
            )
        )
    return next_people


def walk_to_exits(people: list[Person]) -> None:
    for person in people:
        desired: Vec = (0.0, 0.0)
        for exit_x, exit_y in layout.exits:
            to_exit = sub((exit_x, exit_y), person.position)
            # +1 avoids dividing by zero at the exit
            dist = distance(person.position, (exit_x, exit_y)) + 1
            desired = add(desired, scale(params.desired_speed / dist, to_exit))
        acceleration = scale(
            params.max_acceleration / params.desired_speed, sub(desired, person.velocity)
        )
        magnitude = norm(acceleration)
        if magnitude > params.max_acceleration:
            acceleration = scale(params.max_acceleration / magnitude, acceleration)
        person.velocity = add(person.velocity, scale(params.dt, acceleration))


@dataclass
class Simulation:
    people: list[Person]
    steps: int = 0

    @property
    def is_over(self) -> bool:
        return not self.people

    def step(self) -> list[Contact]:
        """Advance one time step and return the contacts between people."""
        walk_to_exits(self.people)
        contacts = push_people(self.people)
        for person in self.people:
            push_off_walls(person, layout.room)
            for obstacle in layout.obstacles:
                push_off_walls(person, obstacle)
            avoid_obstacles(person)
        self.people = move_people(self.people)
        self.steps += 1
        return contacts
