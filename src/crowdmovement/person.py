from dataclasses import dataclass, field
from math import inf
from random import Random
from typing import ClassVar, Self


@dataclass(eq=False, slots=True)
class Person:
    MASS_MEAN: ClassVar[float] = 70  # kg
    RADIUS_MEAN: ClassVar[float] = 0.25  # m
    RADIUS_SPREAD: ClassVar[float] = RADIUS_MEAN / 10
    SPEED_MEAN: ClassVar[float] = 1.5  # m/s
    SPEED_SPREAD: ClassVar[float] = 0.3  # m/s
    RELAXATION_TIME: ClassVar[float] = 0.5  # s
    STRESS_GROWTH: ClassVar[float] = 0.1  # 1/s
    STRESS_DECAY: ClassVar[float] = 0.5  # 1/s
    STRESS_PER_FORCE: ClassVar[float] = STRESS_GROWTH * RELAXATION_TIME / (MASS_MEAN * SPEED_MEAN)

    position: complex
    radius: float = RADIUS_MEAN
    velocity: complex = 0j
    stress: float = 0.0
    desired_speed: float = SPEED_MEAN
    mass: float = field(init=False)
    force: complex = field(default=0j, init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / self.RADIUS_MEAN) ** 2) * self.MASS_MEAN

    @classmethod
    def random(cls, width: float, height: float, rng: Random) -> Self:
        """A person at rest somewhere in a width by height space, with a random radius and speed."""
        radius = rng.uniform(
            cls.RADIUS_MEAN - cls.RADIUS_SPREAD, cls.RADIUS_MEAN + cls.RADIUS_SPREAD
        )
        position = complex(rng.uniform(0, width), rng.uniform(0, height))
        speed = rng.uniform(cls.SPEED_MEAN - cls.SPEED_SPREAD, cls.SPEED_MEAN + cls.SPEED_SPREAD)
        return cls(position, radius, desired_speed=speed)

    def get_pushed(self, force: complex, dt: float) -> None:
        """Get pushed by the force for this step and build up stress."""
        self.force += force
        self.stress += self.STRESS_PER_FORCE * abs(force) * dt

    def walk_to_exit(self, direction: complex) -> None:
        """Pull toward the desired speed in this direction, reached over the relaxation time."""
        gap = self.desired_speed * direction - self.velocity
        self.force += self.mass / self.RELAXATION_TIME * gap

    def move(self, dt: float, speed_limit: float = inf) -> None:
        """Accelerate by the forces of the step, up to the limit, then travel while stress fades."""
        self.velocity += dt / self.mass * self.force
        speed = abs(self.velocity)
        if speed > speed_limit:
            self.velocity *= speed_limit / speed
        self.force = 0j
        self.position += dt * self.velocity
        self.stress -= self.STRESS_DECAY * dt
        if self.stress < 0:
            self.stress = 0.0
        elif self.stress > 1:
            self.stress = 1.0
