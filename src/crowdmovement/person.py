import random as rd
from dataclasses import dataclass, field
from typing import ClassVar, Self

from crowdmovement.geometry import Vec, add, norm, scale, sub


@dataclass(eq=False)
class Person:
    MEAN_MASS: ClassVar[float] = 70  # kg
    MEAN_RADIUS: ClassVar[float] = 25  # cm
    RADIUS_SPREAD: ClassVar[float] = MEAN_RADIUS / 10
    DESIRED_SPEED: ClassVar[float] = 150  # cm/s
    RELAXATION_TIME: ClassVar[float] = 0.5  # s, closes 63% of the gap to the desired speed
    STRESS_GROWTH: ClassVar[float] = 0.1  # 1/s
    STRESS_DECAY: ClassVar[float] = 0.5  # 1/s
    STRESS_PER_FORCE: ClassVar[float] = (
        STRESS_GROWTH * RELAXATION_TIME / (MEAN_MASS * DESIRED_SPEED)
    )

    position: Vec
    radius: float = MEAN_RADIUS
    velocity: Vec = (0.0, 0.0)
    stress: float = 0.0
    mass: float = field(init=False)
    force: Vec = field(default=(0.0, 0.0), init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / self.MEAN_RADIUS) ** 2) * self.MEAN_MASS

    @classmethod
    def random(cls, width: float, height: float) -> Self:
        """A person at rest somewhere in a width by height space, with a random radius."""
        radius = cls.MEAN_RADIUS + (2 * rd.random() - 1) * cls.RADIUS_SPREAD
        position = (
            rd.random() * (width - 2 * radius) + radius,
            rd.random() * (height - 2 * radius) + radius,
        )
        return cls(position, radius)

    def _add_force(self, force: Vec) -> None:
        self.force = add(self.force, force)

    def get_pushed(self, force: Vec, dt: float) -> None:
        """Get pushed by the force for this step and build up stress."""
        self._add_force(force)
        self.stress += self.STRESS_PER_FORCE * norm(force) * dt

    def walk_to_exit(self, direction: Vec) -> None:
        """Pull toward the desired speed in this direction, reached over the relaxation time."""
        desired = scale(self.DESIRED_SPEED, direction)
        gap = sub(desired, self.velocity)
        self._add_force(scale(self.mass / self.RELAXATION_TIME, gap))

    def move(self, dt: float) -> None:
        """Accelerate by the forces of the step, then travel one step while stress fades."""
        self.velocity = add(self.velocity, scale(dt / self.mass, self.force))
        self.force = (0.0, 0.0)
        self.position = add(self.position, scale(dt, self.velocity))
        self.stress = max(0, min(self.stress - self.STRESS_DECAY * dt, 1))
