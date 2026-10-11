from dataclasses import dataclass
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec


@dataclass
class View:
    """Where the room lands on a surface."""

    scale: float  # px per cm
    left: float  # top-left corner of the room on the surface (px)
    top: float

    @classmethod
    def fit(cls, surface_size: tuple[int, int]) -> Self:
        """The room on 3/4 of the surface in both directions, proportions kept, centered."""
        width, height = surface_size
        scale = 0.75 * min(width / params.room_width, height / params.room_height)
        left = (width - params.room_width * scale) / 2
        top = (height - params.room_height * scale) / 2
        return cls(scale, left, top)

    def to_screen(self, point: Vec) -> tuple[int, int]:
        x, y = point
        return (int(x * self.scale + self.left), int(y * self.scale + self.top))
