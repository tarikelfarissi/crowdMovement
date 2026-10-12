"""The collision grid sums the contact forces per cell."""

from crowdmovement.collisions import cell_size, new_collision_grid, record_collisions
from crowdmovement.contact import Contact
from crowdmovement.geometry import Vec
from crowdmovement.person import Person


def contact_at(point: Vec) -> Contact:
    return Contact(Person(point), Person(point), (3, 4), point)


def test_sums_contact_forces_in_their_cell() -> None:
    grid = new_collision_grid()
    record_collisions(
        grid,
        [
            contact_at((0, 0)),
            contact_at((cell_size - 0.1, cell_size - 0.1)),
            contact_at((cell_size, 2 * cell_size)),
        ],
    )
    assert grid[0][0] == 10
    assert grid[1][2] == 5
    assert sum(map(sum, grid)) == 15
