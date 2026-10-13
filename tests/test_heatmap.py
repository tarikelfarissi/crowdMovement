"""The heatmap sums the contact forces per cell, inside the room and up to a margin past its walls."""

from crowdmovement import layout
from crowdmovement.contact import Contact
from crowdmovement.geometry import Vec
from crowdmovement.heatmap import cell_size, margin, new_heatmap, record_contacts
from crowdmovement.person import Person


def contact_at(point: Vec) -> Contact:
    return Contact(Person(point), Person(point), (3, 4), point)


def test_sums_contact_forces_in_their_cell() -> None:
    grid = new_heatmap()
    record_contacts(
        grid,
        [
            contact_at((0, 0)),
            contact_at((cell_size - 0.1, cell_size - 0.1)),
            contact_at((cell_size, 2 * cell_size)),
        ],
    )
    assert sorted(force for column in grid for force in column if force) == [5, 10]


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
    assert grid[0][0] == 5
    assert grid[-1][-1] == 5
