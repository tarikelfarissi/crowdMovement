"""Drawing works on any surface, without opening a window."""

import pygame

import crowdmovement.render as render
from crowdmovement import layout
from crowdmovement.geometry import Vec
from crowdmovement.heatmap import Heatmap, cell_size, margin
from crowdmovement.person import Person
from crowdmovement.view import View


def pixel(surface: pygame.Surface, point: Vec) -> tuple[int, int, int]:
    x, y = View.fit(surface.get_size(), render.room_size).to_pixels(point)
    r, g, b, _ = surface.get_at((int(x), int(y)))
    return (r, g, b)


def test_the_walls_are_closed_except_at_the_exit() -> None:
    surface = pygame.Surface((1920, 1080))
    width, height = render.room_size
    render.draw_room(surface)

    assert pixel(surface, (width / 2, 0)) == render.black
    assert pixel(surface, (0, height / 2)) == render.black
    assert pixel(surface, (width, height / 2)) == render.black
    assert pixel(surface, ((width - layout.exit_width) / 4, height)) == render.black
    assert pixel(surface, (width / 2, height)) == render.white


def test_draws_a_person_at_their_position_and_size() -> None:
    surface = pygame.Surface((1920, 1080))
    person = Person((500, 300))

    render.draw_room(surface)
    render.draw_people(surface, [person])

    x, y = person.position
    assert pixel(surface, (x, y)) != render.white
    assert pixel(surface, (x + 0.9 * person.radius, y)) != render.white
    assert pixel(surface, (x + 1.5 * person.radius, y)) == render.white


HOTTEST, WEAKER, EMPTY = (40, 30), (60, 30), (50, 30)


def cell_center(cell: tuple[int, int]) -> Vec:
    column, row = cell
    return ((column + 0.5) * cell_size - margin, (row + 0.5) * cell_size - margin)


def drawn_heatmap() -> pygame.Surface:
    heatmap = Heatmap.empty()
    for (column, row), force in [(HOTTEST, 100.0), (WEAKER, 25.0)]:
        heatmap.cells[column][row] = force
    surface = pygame.Surface((1920, 1080))
    render.draw_room(surface)
    render.draw_heatmap(surface, heatmap)
    return surface


def test_the_hottest_cell_is_fully_red() -> None:
    assert pixel(drawn_heatmap(), cell_center(HOTTEST)) == (255, 0, 0)


def test_a_weaker_cell_is_lighter() -> None:
    surface = drawn_heatmap()
    _, hottest_green, _ = pixel(surface, cell_center(HOTTEST))
    _, weaker_green, _ = pixel(surface, cell_center(WEAKER))
    assert hottest_green < weaker_green < 255


def test_an_empty_cell_leaves_the_room_white() -> None:
    assert pixel(drawn_heatmap(), cell_center(EMPTY)) == render.white
