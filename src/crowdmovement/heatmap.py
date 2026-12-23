from dataclasses import dataclass
from math import ceil
from typing import ClassVar, Self

from crowdmovement.person import Person


@dataclass(slots=True)
class Heatmap:
    """Contact forces summed over time, per cell of the room."""

    CELL_SIZE: ClassVar[float] = 1.5 * Person.RADIUS_MEAN  # m

    cells: list[list[float]]  # [column][row]

    @classmethod
    def empty(cls, width: float, height: float) -> Self:
        """No force yet over a width by height room."""
        columns = ceil(width / cls.CELL_SIZE)
        rows = ceil(height / cls.CELL_SIZE)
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

    def record(self, point: complex, force: complex, dt: float) -> None:
        """Add the force, over dt, to the cell holding the point.

        A body pushed past a wall counts in the cell at the edge.
        """
        cells = self.cells
        column = int(point.real / self.CELL_SIZE)
        if column < 0:
            column = 0
        elif column >= len(cells):
            column = len(cells) - 1
        column_cells = cells[column]
        row = int(point.imag / self.CELL_SIZE)
        if row < 0:
            row = 0
        elif row >= len(column_cells):
            row = len(column_cells) - 1
        column_cells[row] += abs(force) * dt
