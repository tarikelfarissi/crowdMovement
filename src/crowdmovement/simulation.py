from dataclasses import dataclass, field
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.contact import push_off_polygon, push_people
from crowdmovement.exits import exit_direction, has_left
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.placement import place_people


@dataclass
class Simulation:
    layout: Layout
    people: list[Person]
    heatmap: Heatmap
    steps: int = 0
    max_steps: int = field(init=False)

    @classmethod
    def start(cls, layout: Layout, crowd_size: int) -> Self:
        """The crowd placed at random in the layout, before any force."""
        heatmap = Heatmap.empty(layout.width, layout.height)
        return cls(layout, place_people(layout, crowd_size), heatmap)

    def __post_init__(self) -> None:
        """Allow generous evacuation time: walk along two walls, then file out in single file."""
        path = self.layout.width + self.layout.height + len(self.people) * params.mean_diameter
        self.max_steps = int(path / params.desired_speed / params.dt)

    @property
    def is_over(self) -> bool:
        """Everyone has left, or the run hit its step limit."""
        return not self.people or self.steps >= self.max_steps

    def step(self) -> None:
        """Advance one time step and record its contact forces in the heatmap."""
        record = self.heatmap.record
        push_people(self.people, record)
        for person in self.people:
            wish = exit_direction(person, self.layout.doors)
            wish = push_off_polygon(person, self.layout.room, record, wish)
            for obstacle in self.layout.obstacles:
                wish = push_off_polygon(person, obstacle, record, wish)
            person.walk_to_exit(wish)
        for person in self.people:
            person.move()
        self.people = [person for person in self.people if not has_left(person, self.layout.doors)]
        self.steps += 1
