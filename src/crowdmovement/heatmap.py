from dataclasses import dataclass
from math import ceil
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, norm

cell_size = params.mean_radius  # heatmap cell side
margin = params.distance_outside  # people outside after margin


@dataclass
class Heatmap:
    """Contact forces summed over time, per cell of the room and its margin."""

    cells: list[list[float]]  # [column][row], cell [0][0] starts at (-margin, -margin)

    @classmethod
    def empty(cls, width: float, height: float) -> Self:
        """No force yet over a width by height room and its margin."""
        columns = ceil((width + 2 * margin) / cell_size)
        rows = ceil((height + 2 * margin) / cell_size)
        return cls([[0.0 for _ in range(rows)] for _ in range(columns)])

    def record(self, point: Vec, force: Vec) -> None:
        """Add the force, over one step, to the cell holding the point."""
        x, y = point
        column = int((x + margin) / cell_size)
        row = int((y + margin) / cell_size)
        self.cells[column][row] += norm(force) * params.dt
