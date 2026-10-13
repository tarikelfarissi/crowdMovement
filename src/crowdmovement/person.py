import random as rd
from dataclasses import dataclass, field
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, add, norm, scale


@dataclass(eq=False)
class Person:
    position: Vec
    radius: float = params.mean_radius
    velocity: Vec = (0.0, 0.0)
    stress: float = 0.0
    mass: float = field(init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / params.mean_radius) ** 2) * params.mean_mass

    def apply_force(self, force: Vec) -> None:
        """Undergo the force for one step: accelerate and build up stress."""
        self.velocity = add(self.velocity, scale(params.dt / self.mass, force))
        self.stress += params.stress_per_force * norm(force) * params.dt

    def advance(self) -> None:
        """Travel one step at the current velocity while stress fades."""
        self.position = add(self.position, scale(params.dt, self.velocity))
        self.stress = max(0, min(self.stress - params.stress_decay * params.dt, 1))

    @classmethod
    def random(cls, width: float, height: float) -> Self:
        """A person at rest somewhere in a width by height space, with a random radius."""
        radius = params.mean_radius + (2 * rd.random() - 1) * params.radius_spread
        position = (
            rd.random() * (width - 2 * radius) + radius,
            rd.random() * (height - 2 * radius) + radius,
        )
        return cls(position, radius)
