from dataclasses import dataclass

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact, push_people
from crowdmovement.geometry import signed_distance
from crowdmovement.person import Person
from crowdmovement.walk import walk_to_exit
from crowdmovement.walls import push_off_walls


def has_left(person: Person) -> bool:
    """Whether the person is far enough past a door to count as outside."""
    return any(
        signed_distance(person.position, door) <= -params.distance_outside for door in layout.doors
    )


def move_people(people: list[Person]) -> list[Person]:
    """Advance everyone by one step and drop those who went through a door."""
    remaining = [person for person in people if not has_left(person)]
    for person in remaining:
        person.move()
    return remaining


@dataclass
class Simulation:
    people: list[Person]
    steps: int = 0

    @property
    def is_over(self) -> bool:
        return not self.people

    def step(self) -> list[Contact]:
        """Advance one time step and return the contacts between people."""
        contacts = push_people(self.people)
        for person in self.people:
            pushes = push_off_walls(person, layout.room)
            for obstacle in layout.obstacles:
                pushes += push_off_walls(person, obstacle)
            walk_to_exit(person, pushes)
        self.people = move_people(self.people)
        self.steps += 1
        return contacts
