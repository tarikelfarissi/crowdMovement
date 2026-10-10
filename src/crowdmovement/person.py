import random as rd
from cmath import rect
from dataclasses import dataclass, field
from math import tau
from typing import Self

from crowdmovement.geometry import Vec, norm
from crowdmovement.parameters import max_speed, mean_mass, mean_radius, radius_spread


@dataclass(eq=False)
class Person:
    position: Vec
    radius: float = mean_radius
    velocity: Vec = (0.0, 0.0)
    stress: float = 0.0
    mass: float = field(init=False)
    # TODO remove is_outside. it's useless and costs computation for nothing
    is_outside: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        self.mass = ((self.radius / mean_radius) ** 2) * mean_mass

    def speed(self) -> float:
        return norm(self.velocity)

    @classmethod
    def random(cls, width: float, height: float) -> Self:
        """A person somewhere in a width by height space, with a random radius and velocity."""
        radius = mean_radius + (2 * rd.random() - 1) * radius_spread
        position = (
            rd.random() * (width - 2 * radius) + radius,
            rd.random() * (height - 2 * radius) + radius,
        )
        velocity = rect(rd.random() * max_speed, rd.random() * tau)
        return cls(position, radius, (velocity.real, velocity.imag))
