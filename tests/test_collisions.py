"""The collision grid sums the contact forces per cell."""

from crowdmovement.collisions import cell_size, new_collision_grid, record_collisions
from crowdmovement.person import Person
from crowdmovement.simulation import Contact


def test_sums_contact_forces_in_their_cell() -> None:
    grid = new_collision_grid()
    record_collisions(
        grid,
        [
            Contact(Person((0, 0)), Person((0, 0)), (3, 4)),
            Contact(
                Person((cell_size - 0.1, cell_size - 0.1)),
                Person((cell_size - 0.1, cell_size - 0.1)),
                (3, 4),
            ),
            Contact(Person((cell_size, 2 * cell_size)), Person((cell_size, 2 * cell_size)), (3, 4)),
        ],
    )
    assert grid[0][0] == 10
    assert grid[1][2] == 5
    assert sum(map(sum, grid)) == 15
