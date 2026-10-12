from dataclasses import dataclass
from itertools import combinations

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, add, distance, dot, norm, scale, sub
from crowdmovement.person import Person


@dataclass
class Contact:
    person: Person
    other: Person
    force: Vec = (0.0, 0.0)  # person on other

    @property
    def point(self) -> Vec:
        return scale(0.5, add(self.person.position, self.other.position))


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
