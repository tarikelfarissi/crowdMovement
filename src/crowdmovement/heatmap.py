from dataclasses import dataclass
from math import ceil
from typing import Self

from crowdmovement.geometry import Vec, norm
from crowdmovement.person import Person

cell_size = 1.5 * Person.RADIUS_MEAN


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

    @property
    def columns(self) -> int:
        return len(self.cells)

    @property
    def rows(self) -> int:
        return len(self.cells[0])

    @property
    def hottest(self) -> float:
        return max(map(max, self.cells))

    def record(self, point: Vec, force: Vec, dt: float) -> None:
        """Add the force, over dt, to the cell holding the point."""
        x, y = point
        self.cells[_cell_index(x, self.columns)][_cell_index(y, self.rows)] += norm(force) * dt


def _cell_index(coordinate: float, cell_count: int) -> int:
    """The cell holding the coordinate, the edge one for a body pushed past a wall."""
    return min(max(int(coordinate / cell_size), 0), cell_count - 1)
