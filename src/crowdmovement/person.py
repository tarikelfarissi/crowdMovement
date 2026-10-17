import random as rd
from dataclasses import dataclass, field
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, add, norm, scale, sub


@dataclass(eq=False)
class Person:
    position: Vec
    radius: float = params.mean_radius
    velocity: Vec = (0.0, 0.0)
    stress: float = 0.0
    mass: float = field(init=False)
    force: Vec = field(default=(0.0, 0.0), init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / params.mean_radius) ** 2) * params.mean_mass

    @classmethod
    def random(cls, width: float, height: float) -> Self:
        """A person at rest somewhere in a width by height space, with a random radius."""
        radius = params.mean_radius + (2 * rd.random() - 1) * params.radius_spread
        position = (
            rd.random() * (width - 2 * radius) + radius,
            rd.random() * (height - 2 * radius) + radius,
        )
        return cls(position, radius)

    def _add_force(self, force: Vec) -> None:
        self.force = add(self.force, force)

    def get_pushed(self, force: Vec) -> None:
        """Get pushed by the force for this step and build up stress."""
        self._add_force(force)
        self.stress += params.stress_per_force * norm(force) * params.dt

    def walk_to_exit(self, direction: Vec) -> None:
        """Pull toward the desired speed in this direction, within the max acceleration."""
        desired = scale(params.desired_speed, direction)
        acceleration = scale(
            params.max_acceleration / params.desired_speed, sub(desired, self.velocity)
        )
        magnitude = norm(acceleration)
        if magnitude > params.max_acceleration:
            acceleration = scale(params.max_acceleration / magnitude, acceleration)
        self._add_force(scale(self.mass, acceleration))

    def move(self) -> None:
        """Accelerate by the forces of the step, then travel one step while stress fades."""
        self.velocity = add(self.velocity, scale(params.dt / self.mass, self.force))
        self.force = (0.0, 0.0)
        self.position = add(self.position, scale(params.dt, self.velocity))
        self.stress = max(0, min(self.stress - params.stress_decay * params.dt, 1))
