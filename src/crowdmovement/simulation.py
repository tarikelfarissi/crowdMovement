from dataclasses import dataclass, field

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import push_off_walls, push_people
from crowdmovement.geometry import signed_distance
from crowdmovement.heatmap import Heatmap
from crowdmovement.person import Person
from crowdmovement.placement import place_people
from crowdmovement.walk import accelerate, exit_direction


def has_left(person: Person) -> bool:
    """Whether the person is far enough past a door to count as outside."""
    return any(
        signed_distance(person.position, door) <= -params.distance_outside for door in layout.doors
    )


def step_limit() -> int:
    """Generous evacuation time in steps: walk along two walls, then file out in single file."""
    path = layout.room_width + layout.room_height + params.people_count * params.mean_diameter
    return int(path / params.desired_speed / params.dt)


@dataclass
class Simulation:
    people: list[Person] = field(default_factory=place_people)
    heatmap: Heatmap = field(default_factory=Heatmap.empty)
    steps: int = 0
    max_steps: int = field(default_factory=step_limit)

    @property
    def is_over(self) -> bool:
        """Everyone has left, or the run hit its step limit"""
        return not self.people or self.steps >= self.max_steps

    def step(self) -> None:
        """Advance one time step and record its contact forces in the heatmap."""
        record = self.heatmap.record
        push_people(self.people, record)
        for person in self.people:
            wish = exit_direction(person)
            wish = push_off_walls(person, layout.room, record, wish)
            for obstacle in layout.obstacles:
                wish = push_off_walls(person, obstacle, record, wish)
            accelerate(person, wish)
        for person in self.people:
            person.advance()
        self.people = [person for person in self.people if not has_left(person)]
        self.steps += 1
