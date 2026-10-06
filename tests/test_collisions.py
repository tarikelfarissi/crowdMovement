"""The collision grid counts contact points per cell."""

from crowdmovement.collisions import cell_size, new_collision_grid, record_collisions


def test_counts_contacts_in_their_cell() -> None:
    grid = new_collision_grid()
    record_collisions(
        grid, [(0.0, 0.0), (cell_size - 0.1, cell_size - 0.1), (cell_size, 2 * cell_size)]
    )
    assert grid[0][0] == 2
    assert grid[1][2] == 1
    assert sum(map(sum, grid)) == 3
