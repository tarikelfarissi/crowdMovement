import random as rd
from cmath import rect
from dataclasses import dataclass, field
from math import tau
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

    def speed(self) -> float:
        return norm(self.velocity)

    def apply_force(self, force: Vec) -> None:
        """Undergo the force for one step: accelerate and build up stress."""
        self.velocity = add(self.velocity, scale(params.dt / self.mass, force))
        self.stress += params.stress_per_force * norm(force) * params.dt

    @classmethod
    def random(cls, width: float, height: float) -> Self:
        """A person somewhere in a width by height space, with a random radius and velocity."""
        radius = params.mean_radius + (2 * rd.random() - 1) * params.radius_spread
        position = (
            rd.random() * (width - 2 * radius) + radius,
            rd.random() * (height - 2 * radius) + radius,
        )
        velocity = rect(rd.random() * params.max_speed, rd.random() * tau)
        return cls(position, radius, (velocity.real, velocity.imag))
