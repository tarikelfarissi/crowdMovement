from dataclasses import dataclass
from math import ceil
from typing import Self

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import norm

cell_size = 5  # heatmap cell side (cm)
margin = params.distance_outside  # people stay up to this far past a door


@dataclass
class Heatmap:
    """Contact forces summed over time, per cell of the room and its margin."""

    cells: list[list[float]]  # [column][row], cell [0][0] starts at (-margin, -margin)

    @classmethod
    def empty(cls) -> Self:
        columns = ceil((layout.room_width + 2 * margin) / cell_size)
        rows = ceil((layout.room_height + 2 * margin) / cell_size)
        return cls([[0.0 for _ in range(rows)] for _ in range(columns)])

    def record(self, contacts: list[Contact]) -> None:
        for contact in contacts:
            x, y = contact.point
            column = int((x + margin) / cell_size)
            row = int((y + margin) / cell_size)
            self.cells[column][row] += norm(contact.force) * params.dt
