"""The heatmap sums the contact forces over time per cell of the room."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.heatmap import Heatmap, cell_size

WIDTH, HEIGHT = 300, 200
FORCE = (3, 4)


def test_sums_contact_forces_over_time_in_their_cell() -> None:
    heatmap = Heatmap.empty(WIDTH, HEIGHT)
    heatmap.record((0, 0), FORCE)
    heatmap.record((cell_size - 0.1, cell_size - 0.1), FORCE)
    heatmap.record((cell_size, 2 * cell_size), FORCE)
    forces = sorted(force for column in heatmap.cells for force in column if force)
    assert forces == pytest.approx([5 * params.dt, 10 * params.dt])


def test_covers_the_room_from_corner_to_corner() -> None:
    heatmap = Heatmap.empty(WIDTH, HEIGHT)
    heatmap.record((0, 0), FORCE)
    heatmap.record((WIDTH - 0.1, HEIGHT - 0.1), FORCE)
    assert heatmap.cells[0][0] > 0
    assert heatmap.cells[-1][-1] > 0
