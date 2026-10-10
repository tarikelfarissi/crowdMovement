import random as rd
from cmath import rect
from dataclasses import dataclass, field
from math import tau
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, norm


@dataclass(eq=False)
class Person:
    position: Vec
    radius: float = params.mean_radius
    velocity: Vec = (0.0, 0.0)
    stress: float = 0.0
    mass: float = field(init=False)
    # TODO remove is_outside. it's useless and costs computation for nothing
    is_outside: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / params.mean_radius) ** 2) * params.mean_mass

    def speed(self) -> float:
        return norm(self.velocity)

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
