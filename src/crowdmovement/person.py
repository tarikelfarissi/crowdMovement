from dataclasses import dataclass, field
from random import Random
from typing import ClassVar, Self

from crowdmovement.geometry import Vec, add, norm, scale, sub


@dataclass(eq=False)
class Person:
    MASS_MEAN: ClassVar[float] = 70  # kg
    RADIUS_MEAN: ClassVar[float] = 25  # cm
    RADIUS_SPREAD: ClassVar[float] = RADIUS_MEAN / 10
    SPEED_MEAN: ClassVar[float] = 150  # cm/s
    SPEED_SPREAD: ClassVar[float] = SPEED_MEAN / 10
    RELAXATION_TIME: ClassVar[float] = 0.5  # s
    STRESS_GROWTH: ClassVar[float] = 0.1  # 1/s
    STRESS_DECAY: ClassVar[float] = 0.5  # 1/s
    STRESS_PER_FORCE: ClassVar[float] = STRESS_GROWTH * RELAXATION_TIME / (MASS_MEAN * SPEED_MEAN)

    position: Vec
    radius: float = RADIUS_MEAN
    velocity: Vec = (0.0, 0.0)
    stress: float = 0.0
    desired_speed: float = SPEED_MEAN
    mass: float = field(init=False)
    force: Vec = field(default=(0.0, 0.0), init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / self.RADIUS_MEAN) ** 2) * self.MASS_MEAN

    @classmethod
    def random(cls, width: float, height: float, rng: Random) -> Self:
        """A person at rest somewhere in a width by height space, with a random radius and speed."""
        radius = _uniform(rng, cls.RADIUS_MEAN, cls.RADIUS_SPREAD)
        position = (
            rng.random() * (width - 2 * radius) + radius,
            rng.random() * (height - 2 * radius) + radius,
        )
        speed = _uniform(rng, cls.SPEED_MEAN, cls.SPEED_SPREAD)
        return cls(position, radius, desired_speed=speed)

    def _add_force(self, force: Vec) -> None:
        self.force = add(self.force, force)

    def get_pushed(self, force: Vec, dt: float) -> None:
        """Get pushed by the force for this step and build up stress."""
        self._add_force(force)
        self.stress += self.STRESS_PER_FORCE * norm(force) * dt

    def walk_to_exit(self, direction: Vec) -> None:
        """Pull toward the desired speed in this direction, reached over the relaxation time."""
        desired = scale(self.desired_speed, direction)
        gap = sub(desired, self.velocity)
        self._add_force(scale(self.mass / self.RELAXATION_TIME, gap))

    def move(self, dt: float) -> None:
        """Accelerate by the forces of the step, then travel one step while stress fades."""
        self.velocity = add(self.velocity, scale(dt / self.mass, self.force))
        self.force = (0.0, 0.0)
        self.position = add(self.position, scale(dt, self.velocity))
        self.stress = max(0, min(self.stress - self.STRESS_DECAY * dt, 1))


def _uniform(rng: Random, mean: float, spread: float) -> float:
    return mean + (2 * rng.random() - 1) * spread
