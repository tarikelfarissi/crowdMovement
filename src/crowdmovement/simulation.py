from dataclasses import dataclass, field
from math import inf
from random import Random
from typing import ClassVar, Self

from crowdmovement.contact import (
    Recorder,
    WallGrid,
    along_wall,
    ignore,
    is_inside,
    overlaps,
    push_off_walls,
    push_people,
)
from crowdmovement.exits import exit_direction, exit_target, has_left
from crowdmovement.layout import Layout, closed
from crowdmovement.person import Person


@dataclass(slots=True)
class Simulation:
    DT: ClassVar[float] = 0.01  # s
    SETTLE_TIME: ClassVar[float] = 1  # s
    MAX_SPAWN_DRAWS: ClassVar[int] = 1000

    layout: Layout
    people: list[Person]
    steps: int = 0
    stall_time: float = 10  # s
    last_exit: float = 0.0  # s
    wall_grid: WallGrid = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        self.wall_grid = WallGrid.of(self.layout)

    @classmethod
    def start(cls, layout: Layout, crowd_size: int, rng: Random) -> Self:
        """Spawn the crowd with the doors closed, then open them."""
        filling = cls(closed(layout), [])
        filling._fill(crowd_size, rng)
        for person in filling.people:
            person.stress = 0.0
        return cls(layout, filling.people)

    @property
    def elapsed(self) -> float:
        return self.steps * self.DT

    @property
    def deadline(self) -> float:
        """The stall time after the last exit, or after the slowest walk along two walls to a door."""
        slowest = Person.SPEED_MEAN - Person.SPEED_SPREAD
        walk = (self.layout.width + self.layout.height) / slowest
        return max(walk, self.last_exit) + self.stall_time

    @property
    def is_over(self) -> bool:
        """Everyone has left, or nobody left before the deadline."""
        return not self.people or self.elapsed >= self.deadline

    def run(self, record: Recorder) -> None:
        while not self.is_over:
            self.step(record)

    def _fill(self, crowd_size: int, rng: Random) -> None:
        """Spawn everyone at random places, then let them push each other apart."""
        self.people = [self._random_person(rng) for _ in range(crowd_size)]
        # Without a limit, people who overlap a lot throw each other through the walls
        fastest_walk = Person.SPEED_MEAN + Person.SPEED_SPREAD
        for _ in range(round(self.SETTLE_TIME / self.DT)):
            self.step(ignore, speed_limit=fastest_walk)

    def _random_person(self, rng: Random) -> Person:
        """A random person standing clear of the walls and obstacles."""
        for _ in range(self.MAX_SPAWN_DRAWS):
            person = Person.random(self.layout.width, self.layout.height, rng)
            blocked = any(overlaps(person, obstacle) for obstacle in self.layout.obstacles)
            if is_inside(person, self.layout.room) and not blocked:
                return person
        raise ValueError(f"No free spot for a body in {self.MAX_SPAWN_DRAWS} draws")

    def step(self, record: Recorder, speed_limit: float = inf) -> list[Person]:
        """Advance one time step, nobody going over the limit, and record its contact forces.

        Returns the people who left during this step.
        """
        push_people(self.people, self.DT, record)
        for person in self.people:
            wish = exit_direction(person, self.layout)
            wall = push_off_walls(person, self.wall_grid.near(person), self.DT, record)
            if wall is not None:
                wish = along_wall(wish, wall, exit_target(person, self.layout))
            person.walk_to_exit(wish)
        for person in self.people:
            person.move(self.DT, speed_limit)
        left = [person for person in self.people if has_left(person, self.layout)]
        self.steps += 1
        if left:
            self.last_exit = self.elapsed
            self.people = [person for person in self.people if person not in left]
        return left


def outcome(simulation: Simulation) -> str:
    """How the run ended, or where it stands if it was stopped before its end."""
    inside = len(simulation.people)
    if not inside:
        return f"evacuated in {simulation.last_exit:g} s"
    if simulation.is_over:
        return f"stalled with {inside} still inside, none left since {simulation.last_exit:g} s"
    return f"stopped at {simulation.elapsed:g} s with {inside} still inside"
