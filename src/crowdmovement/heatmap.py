from dataclasses import dataclass
from math import ceil
from typing import Self

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec, norm

cell_size = params.mean_radius  # heatmap cell side


@dataclass
class Heatmap:
    """Contact forces summed over time, per cell of the room."""

    cells: list[list[float]]  # [column][row]

    @classmethod
    def empty(cls, width: float, height: float) -> Self:
        """No force yet over a width by height room."""
        columns = ceil(width / cell_size)
        rows = ceil(height / cell_size)
        return cls([[0.0 for _ in range(rows)] for _ in range(columns)])

    def record(self, point: Vec, force: Vec) -> None:
        """Add the force, over one step, to the cell holding the point."""
        x, y = point
        columns, rows = len(self.cells), len(self.cells[0])
        self.cells[_cell_index(x, columns)][_cell_index(y, rows)] += norm(force) * params.dt


def _cell_index(coordinate: float, cell_count: int) -> int:
    """The cell holding the coordinate, the edge one for a body pushed past a wall."""
    return min(max(int(coordinate / cell_size), 0), cell_count - 1)
