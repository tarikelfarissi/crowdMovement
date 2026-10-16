"""Drawing works on any surface, without opening a window."""

import pygame

import crowdmovement.render as render
from crowdmovement import layout
from crowdmovement.geometry import Vec
from crowdmovement.heatmap import Heatmap, cell_size, margin
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation
from crowdmovement.view import View


def pixel(surface: pygame.Surface, point: Vec) -> tuple[int, int, int]:
    x, y = View.fit(surface.get_size(), render.room_size).to_pixels(point)
    r, g, b, _ = surface.get_at((int(x), int(y)))
    return (r, g, b)


def frame(simulation: Simulation) -> pygame.Surface:
    surface = pygame.Surface((1920, 1080))
    render.draw_frame(surface, simulation)
    return surface


def test_the_walls_are_closed_except_at_the_exit() -> None:
    surface = frame(Simulation([]))
    width, height = render.room_size

    assert pixel(surface, (width / 2, 0)) == render.black
    assert pixel(surface, (0, height / 2)) == render.black
    assert pixel(surface, (width, height / 2)) == render.black
    assert pixel(surface, ((width - layout.exit_width) / 4, height)) == render.black
    assert pixel(surface, (width / 2, height)) == render.white


def test_draws_a_person_at_their_position_and_size() -> None:
    person = Person((500, 300))
    surface = frame(Simulation([person]))

    x, y = person.position
    assert pixel(surface, (x, y)) != render.white
    assert pixel(surface, (x + 0.9 * person.radius, y)) != render.white
    assert pixel(surface, (x + 1.5 * person.radius, y)) == render.white


HOTTEST, WEAKER, EMPTY = (40, 30), (60, 30), (50, 30)


def cell_center(cell: tuple[int, int]) -> Vec:
    column, row = cell
    return ((column + 0.5) * cell_size - margin, (row + 0.5) * cell_size - margin)


def two_hot_cells() -> Heatmap:
    heatmap = Heatmap.empty()
    for (column, row), force in [(HOTTEST, 100.0), (WEAKER, 25.0)]:
        heatmap.cells[column][row] = force
    return heatmap


def test_the_hottest_cell_is_fully_red() -> None:
    surface = frame(Simulation([], two_hot_cells()))
    assert pixel(surface, cell_center(HOTTEST)) == (255, 0, 0)


def test_a_weaker_cell_is_lighter() -> None:
    surface = frame(Simulation([], two_hot_cells()))
    _, hottest_green, _ = pixel(surface, cell_center(HOTTEST))
    _, weaker_green, _ = pixel(surface, cell_center(WEAKER))
    assert hottest_green < weaker_green < 255


def test_an_empty_cell_leaves_the_room_white() -> None:
    surface = frame(Simulation([], two_hot_cells()))
    assert pixel(surface, cell_center(EMPTY)) == render.white


def test_the_heatmap_is_hidden_while_anyone_is_inside() -> None:
    surface = frame(Simulation([Person((700, 400))], two_hot_cells()))
    assert pixel(surface, cell_center(HOTTEST)) == render.white


def test_the_walls_stay_over_the_heatmap() -> None:
    hot_everywhere = Heatmap([[1.0] * len(column) for column in Heatmap.empty().cells])
    width, _ = render.room_size
    assert pixel(frame(Simulation([], hot_everywhere)), (width / 2, 0)) == render.black
