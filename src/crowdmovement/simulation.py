from dataclasses import dataclass, field
from math import pi, sqrt
from random import Random
from typing import ClassVar, Self

from crowdmovement.contact import (
    WIDEST_BODY,
    PeopleGrid,
    Recorder,
    WallGrid,
    along_wall,
    ignore,
    in_contact,
    is_inside,
    overlaps,
    push_off_walls,
    push_people,
)
from crowdmovement.exits import exit_direction, exit_target, has_left
from crowdmovement.geometry import area
from crowdmovement.layout import Layout, closed
from crowdmovement.person import Person

DISC_PACKING_LIMIT = pi / (2 * sqrt(3))  # densest disc packing


def check_fits(layout: Layout, crowd_size: int) -> None:
    """Raise ValueError if the crowd can't fit, even packed at best."""
    floor = area(layout.room) - sum(area(obstacle) for obstacle in layout.obstacles)
    needed = crowd_size * pi * Person.RADIUS_MEAN**2
    available = DISC_PACKING_LIMIT * floor
    if needed > available:
        raise ValueError(
            f"{crowd_size} people need {needed:.1f} m², the room fits {available:.1f} m² at most"
        )


@dataclass(slots=True)
class Simulation:
    DT: ClassVar[float] = 0.01  # s
    SPAWN_INTERVAL: ClassVar[float] = 0.1  # s, to make room after a spawn on a taken spot
    SETTLE_TIME: ClassVar[float] = 1  # s
    MAX_SPAWN_DRAWS: ClassVar[int] = 1000
    FREE_SPOT_DRAWS: ClassVar[int] = 5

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
        check_fits(layout, crowd_size)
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
        """Spawn people one by one, then let the crowd settle."""
        grid = PeopleGrid.of(self.people, WIDEST_BODY)
        while len(self.people) < crowd_size:
            self._spawn(rng, grid)
        self._settle(self.SETTLE_TIME)

    def _spawn(self, rng: Random, grid: PeopleGrid) -> None:
        """Add a person on a free spot, or on a taken one if none turns up, pushing the others aside.

        Keeps the grid in step with the crowd.
        """
        for _ in range(self.FREE_SPOT_DRAWS):
            newcomer = self._newcomer(rng)
            if not any(in_contact(newcomer, other) for other in grid.near(newcomer)):
                self.people.append(newcomer)
                grid.add(newcomer)
                return
        self.people.append(newcomer)
        self._settle(self.SPAWN_INTERVAL)
        grid.refill(self.people)

    def _newcomer(self, rng: Random) -> Person:
        """A random person standing clear of the walls and obstacles."""
        for _ in range(self.MAX_SPAWN_DRAWS):
            newcomer = Person.random(self.layout.width, self.layout.height, rng)
            blocked = any(overlaps(newcomer, obstacle) for obstacle in self.layout.obstacles)
            if is_inside(newcomer, self.layout.room) and not blocked:
                return newcomer
        raise ValueError(f"No free spot for a body in {self.MAX_SPAWN_DRAWS} draws")

    def _settle(self, duration: float) -> None:
        for _ in range(round(duration / self.DT)):
            self.step(ignore)

    def step(self, record: Recorder) -> None:
        """Advance one time step and record its contact forces."""
        push_people(self.people, self.DT, record)
        for person in self.people:
            wish = exit_direction(person, self.layout)
            wall = push_off_walls(person, self.wall_grid.near(person), self.DT, record)
            if wall is not None:
                wish = along_wall(wish, wall, exit_target(person, self.layout))
            person.walk_to_exit(wish)
        for person in self.people:
            person.move(self.DT)
        inside = [person for person in self.people if not has_left(person, self.layout)]
        self.steps += 1
        if len(inside) < len(self.people):
            self.last_exit = self.elapsed
        self.people = inside


def outcome(simulation: Simulation) -> str:
    """How the run ended, or where it stands if it was stopped before its end."""
    inside = len(simulation.people)
    if not inside:
        return f"evacuated in {simulation.last_exit:g} s"
    if simulation.is_over:
        return f"stalled with {inside} still inside, none left since {simulation.last_exit:g} s"
    return f"stopped at {simulation.elapsed:g} s with {inside} still inside"
