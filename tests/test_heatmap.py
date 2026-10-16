"""The heatmap sums the contact forces over time per cell, inside the room and up to a margin past its walls."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import Vec
from crowdmovement.heatmap import Heatmap, cell_size, margin


def contact_at(point: Vec) -> Contact:
    return Contact((3, 4), point)


def test_sums_contact_forces_over_time_in_their_cell() -> None:
    heatmap = Heatmap.empty()
    heatmap.record(
        [
            contact_at((0, 0)),
            contact_at((cell_size - 0.1, cell_size - 0.1)),
            contact_at((cell_size, 2 * cell_size)),
        ]
    )
    forces = sorted(force for column in heatmap.cells for force in column if force)
    assert forces == pytest.approx([5 * params.dt, 10 * params.dt])


def test_covers_the_margin_on_every_side() -> None:
    heatmap = Heatmap.empty()
    near = margin - 0.1
    heatmap.record(
        [
            contact_at((-near, -near)),
            contact_at((layout.room_width + near, layout.room_height + near)),
        ]
    )
    assert heatmap.cells[0][0] > 0
    assert heatmap.cells[-1][-1] > 0
