from dataclasses import dataclass, field
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.contact import along_wall, push_off_walls, push_people
from crowdmovement.exits import exit_direction, exit_target, has_left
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
    dt: float = 0.01  # s
    stall_time: float = 10  # s
    deadline: float = field(init=False)  # s

    @classmethod
    def start(cls, layout: Layout, crowd_size: int) -> Self:
        """The crowd placed at random in the layout, before any force."""
        heatmap = Heatmap.empty(layout.width, layout.height)
        return cls(layout, place_people(layout, crowd_size), heatmap)

    def __post_init__(self) -> None:
        """Leave time to walk along two walls to a door, then the usual stall time."""
        walk = (self.layout.width + self.layout.height) / params.desired_speed
        self.deadline = walk + self.stall_time

    @property
    def is_over(self) -> bool:
        """Everyone has left, or nobody left before the deadline."""
        return not self.people or self.steps * self.dt >= self.deadline

    def step(self) -> None:
        """Advance one time step and record its contact forces in the heatmap."""
        record = self.heatmap.record
        push_people(self.people, self.dt, record)
        for person in self.people:
            wish = exit_direction(person, self.layout)
            wall = push_off_walls(person, self.layout.polygons, self.dt, record)
            if wall is not None:
                wish = along_wall(wish, wall, exit_target(person, self.layout))
            person.walk_to_exit(wish)
        for person in self.people:
            person.move(self.dt)
        inside = [person for person in self.people if not has_left(person, self.layout)]
        self.steps += 1
        if len(inside) < len(self.people):
            self.deadline = self.steps * self.dt + self.stall_time
        self.people = inside
