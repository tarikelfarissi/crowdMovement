from dataclasses import dataclass, field

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import push_people
from crowdmovement.geometry import signed_distance
from crowdmovement.heatmap import Heatmap
from crowdmovement.person import Person
from crowdmovement.placement import place_people
from crowdmovement.walk import walk_to_exit
from crowdmovement.walls import push_off_walls


def has_left(person: Person) -> bool:
    """Whether the person is far enough past a door to count as outside."""
    return any(
        signed_distance(person.position, door) <= -params.distance_outside for door in layout.doors
    )


@dataclass
class Simulation:
    people: list[Person] = field(default_factory=place_people)
    heatmap: Heatmap = field(default_factory=Heatmap.empty)
    steps: int = 0

    @property
    def is_over(self) -> bool:
        return not self.people

    def step(self) -> None:
        """Advance one time step and record its contacts in the heatmap."""
        contacts = push_people(self.people)
        for person in self.people:
            pushes = push_off_walls(person, layout.room)
            for obstacle in layout.obstacles:
                pushes += push_off_walls(person, obstacle)
            walk_to_exit(person, pushes)
            contacts += [push.contact for push in pushes]
        self.heatmap.record(contacts)
        for person in self.people:
            person.advance()
        self.people = [person for person in self.people if not has_left(person)]
        self.steps += 1
