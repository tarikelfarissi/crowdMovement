from dataclasses import dataclass

from crowdmovement.geometry import Vec, add, scale
from crowdmovement.person import Person


@dataclass
class Contact:
    person: Person
    other: Person
    force: Vec = (0.0, 0.0)  # person on other

    @property
    def point(self) -> Vec:
        return scale(0.5, add(self.person.position, self.other.position))
