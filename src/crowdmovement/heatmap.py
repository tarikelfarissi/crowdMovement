from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil
from typing import ClassVar, Self

from crowdmovement.person import Person


@dataclass(slots=True)
class Heatmap:
    """Contact forces summed over time, per cell of the room."""

    CELL_SIZE: ClassVar[float] = Person.RADIUS_MEAN  # m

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

    def blurred(self) -> "Heatmap":
        """The same force, each cell shared with the ones around it, so a contact is a soft spot."""
        columns = [_blurred_line(column) for column in self.cells]
        rows = [_blurred_line(row) for row in zip(*columns, strict=True)]
        return Heatmap([list(column) for column in zip(*rows, strict=True)])


def _blurred_line(line: Sequence[float]) -> list[float]:
    """Each cell keeps half of its force and gives a quarter to each side, or to itself at an end."""
    befores = [line[0], *line[:-1]]
    afters = [*line[1:], line[-1]]
    cells = zip(befores, line, afters, strict=True)
    return [(before + 2 * cell + after) / 4 for before, cell, after in cells]
