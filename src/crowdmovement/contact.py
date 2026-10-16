from dataclasses import dataclass
from itertools import combinations

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, distance, dot, scale, squared_distance, sub
from crowdmovement.person import Person


@dataclass
class Contact:
    """A body pressed: how hard and where it stands."""

    force: Vec
    point: Vec


def in_contact(person: Person, other: Person) -> bool:
    reach = person.radius + other.radius
    return squared_distance(person.position, other.position) < reach * reach


def force_between(person: Person, other: Person) -> Vec:
    """Spring-damper force between two touching people, pushing other away."""
    dist = distance(person.position, other.position)
    overlap = person.radius + other.radius - dist
    # Superposed people have no direction between them: push along x
    direction = scale(1 / dist, sub(other.position, person.position)) if dist > 0 else (1.0, 0.0)
    approach_speed = dot(sub(person.velocity, other.velocity), direction)
    # Scaled by the reduced mass so the gap between the discs follows the spring-damper law
    reduced_mass = person.mass * other.mass / (person.mass + other.mass)
    # People push each other, never pull
    magnitude = reduced_mass * max(
        0.0, params.contact_stiffness * overlap + params.contact_damping * approach_speed
    )
    return scale(magnitude, direction)


def push_people(people: list[Person]) -> list[Contact]:
    """Apply every contact of this step and return them, one per pressed person."""
    pairs = [
        (person, other) for person, other in combinations(people, 2) if in_contact(person, other)
    ]
    forces = [force_between(person, other) for person, other in pairs]
    contacts: list[Contact] = []
    for (person, other), force in zip(pairs, forces, strict=True):
        on_person = scale(-1, force)
        person.apply_force(on_person)
        other.apply_force(force)
        contacts += [Contact(on_person, person.position), Contact(force, other.position)]
    return contacts
