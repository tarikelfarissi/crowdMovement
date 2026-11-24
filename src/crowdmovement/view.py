from dataclasses import dataclass
from typing import ClassVar, Self

from crowdmovement.geometry import Vec


@dataclass
class View:
    """Where the room lands on a surface."""

    FILL: ClassVar[float] = 0.75  # of the surface, in both directions

    scale: float  # px per m
    left: float  # top-left corner of the room on the surface (px)
    top: float

    @classmethod
    def fit(cls, surface_size: tuple[int, int], room_size: tuple[float, float]) -> Self:
        """The room on 3/4 of the surface in both directions, proportions kept, centered."""
        surface_width, surface_height = surface_size
        room_width, room_height = room_size
        scale = cls.FILL * min(surface_width / room_width, surface_height / room_height)
        left = (surface_width - room_width * scale) / 2
        top = (surface_height - room_height * scale) / 2
        return cls(scale, left, top)

    def to_pixels(self, point: Vec) -> Vec:
        x, y = point
        return (x * self.scale + self.left, y * self.scale + self.top)
