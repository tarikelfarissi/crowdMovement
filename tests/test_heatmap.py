"""The heatmap sums the contact forces over time per cell of the room."""

import pytest

from crowdmovement.heatmap import Heatmap
from crowdmovement.simulation import Simulation

CELL_SIZE = Heatmap.CELL_SIZE
WIDTH, HEIGHT = 3, 2
FORCE = 3 + 4j


def test_sums_contact_forces_over_time_in_their_cell() -> None:
    heatmap = Heatmap.empty(WIDTH, HEIGHT)
    heatmap.record(0j, FORCE, Simulation.DT)
    heatmap.record(complex(CELL_SIZE - 0.001, CELL_SIZE - 0.001), FORCE, Simulation.DT)
    heatmap.record(complex(CELL_SIZE, 2 * CELL_SIZE), FORCE, Simulation.DT)
    forces = sorted(force for column in heatmap.cells for force in column if force)
    assert forces == pytest.approx([5 * Simulation.DT, 10 * Simulation.DT])


def recorded_cells(point: complex) -> list[tuple[int, int]]:
    heatmap = Heatmap.empty(WIDTH, HEIGHT)
    heatmap.record(point, FORCE, Simulation.DT)
    return [
        (column, row)
        for column, forces in enumerate(heatmap.cells)
        for row, force in enumerate(forces)
        if force
    ]


def last_cell() -> tuple[int, int]:
    cells = Heatmap.empty(WIDTH, HEIGHT).cells
    return len(cells) - 1, len(cells[0]) - 1


def test_records_in_the_cell_under_the_point() -> None:
    assert recorded_cells(complex(1.5 * CELL_SIZE, 2.5 * CELL_SIZE)) == [(1, 2)]


def test_a_point_past_the_far_edge_lands_in_the_last_cell() -> None:
    assert recorded_cells(complex(WIDTH + 0.5, HEIGHT + 0.5)) == [last_cell()]


def test_a_point_before_the_origin_lands_in_the_first_cell() -> None:
    assert recorded_cells(-0.3 - 0.3j) == [(0, 0)]


def test_covers_the_room_from_corner_to_corner() -> None:
    heatmap = Heatmap.empty(WIDTH, HEIGHT)
    heatmap.record(0j, FORCE, Simulation.DT)
    heatmap.record(complex(WIDTH - 0.001, HEIGHT - 0.001), FORCE, Simulation.DT)
    assert heatmap.cells[0][0] > 0
    assert heatmap.cells[-1][-1] > 0


def test_blurring_shares_the_force_of_a_cell_with_its_neighbours() -> None:
    heatmap = Heatmap([[0, 0, 0], [0, 16, 0], [0, 0, 0]])
    assert heatmap.blurred().cells == [[1, 2, 1], [2, 4, 2], [1, 2, 1]]


def test_blurring_loses_no_force_at_the_edges() -> None:
    heatmap = Heatmap([[16, 0], [0, 0]])
    assert heatmap.blurred().cells == [[9, 3], [3, 1]]
