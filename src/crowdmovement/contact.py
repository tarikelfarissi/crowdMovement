from dataclasses import dataclass
from itertools import combinations

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, add, distance, dot, scale, squared_distance, sub
from crowdmovement.person import Person


@dataclass
class Contact:
    """Two bodies pressing on each other: the force on one of them and where they touch."""

    force: Vec
    point: Vec


def in_contact(person: Person, other: Person) -> bool:
    reach = person.radius + other.radius
    return squared_distance(person.position, other.position) < reach * reach


def contact_between(person: Person, other: Person) -> Contact:
    """Spring-damper contact between two touching people, with the force on the other."""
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
    point = scale(0.5, add(person.position, other.position))
    return Contact(scale(magnitude, direction), point)


def push_people(people: list[Person]) -> list[Contact]:
    """Apply every contact of this step and return them."""
    pairs = [
        (person, other) for person, other in combinations(people, 2) if in_contact(person, other)
    ]
    contacts = [contact_between(person, other) for person, other in pairs]
    for (person, other), contact in zip(pairs, contacts, strict=True):
        person.apply_force(scale(-1, contact.force))
        other.apply_force(contact.force)
    return contacts
