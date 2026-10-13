"""The heatmap sums the contact forces over time per cell, inside the room and up to a margin past its walls."""

import pytest

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import Vec
from crowdmovement.heatmap import cell_size, margin, new_heatmap, record_contacts
from crowdmovement.person import Person


def contact_at(point: Vec) -> Contact:
    return Contact(Person(point), Person(point), (3, 4), point)


def test_sums_contact_forces_over_time_in_their_cell() -> None:
    grid = new_heatmap()
    record_contacts(
        grid,
        [
            contact_at((0, 0)),
            contact_at((cell_size - 0.1, cell_size - 0.1)),
            contact_at((cell_size, 2 * cell_size)),
        ],
    )
    forces = sorted(force for column in grid for force in column if force)
    assert forces == pytest.approx([5 * params.dt, 10 * params.dt])


def test_covers_the_margin_on_every_side() -> None:
    grid = new_heatmap()
    near = margin - 0.1
    record_contacts(
        grid,
        [
            contact_at((-near, -near)),
            contact_at((layout.room_width + near, layout.room_height + near)),
        ],
    )
    assert grid[0][0] > 0
    assert grid[-1][-1] > 0
