from math import sqrt
from typing import NamedTuple

import pygame

from crowdmovement.heatmap import Heatmap, cell_size
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation
from crowdmovement.view import View

# TODO evaluate Dear PyGui for rendering


class Color(NamedTuple):
    red: int
    green: int
    blue: int


WHITE = Color(255, 255, 255)
BLACK = Color(0, 0, 0)
GREY = Color(100, 100, 100)
RED = Color(255, 0, 0)
DARK_RED = Color(200, 0, 0)
WALL_WIDTH = 3  # px


def _blend(start: Color, end: Color, t: float) -> Color:
    """start at t = 0, end at t = 1."""
    return Color(*(a + int((b - a) * t) for a, b in zip(start, end, strict=True)))


def draw_frame(surface: pygame.Surface, simulation: Simulation) -> None:
    """The people while anyone is inside, then the heatmap they left."""
    layout = simulation.layout
    view = View.fit(surface.get_size(), (layout.width, layout.height))
    surface.fill(WHITE)
    if simulation.is_over:
        draw_heatmap(surface, view, simulation.heatmap, layout)
    else:
        draw_people(surface, view, simulation.people)
    draw_room(surface, view, layout)


def draw_room(surface: pygame.Surface, view: View, layout: Layout) -> None:
    for polygon in layout.polygons:
        for wall in polygon.walls:
            pygame.draw.line(
                surface, BLACK, view.to_pixels(wall.start), view.to_pixels(wall.end), WALL_WIDTH
            )


def draw_people(surface: pygame.Surface, view: View, people: list[Person]) -> None:
    for person in people:
        pygame.draw.circle(
            surface,
            _blend(GREY, DARK_RED, min(person.stress, 1)),
            view.to_pixels(person.position),
            person.radius * view.scale,
        )


def draw_heatmap(surface: pygame.Surface, view: View, heatmap: Heatmap, layout: Layout) -> None:
    """Paint every cell with heat, leaving the others untouched."""
    cell_pixels = cell_size * view.scale
    size = (round(heatmap.columns * cell_pixels), round(heatmap.rows * cell_pixels))
    # The last column and row overhang the room: the grid is rounded up to whole cells
    room_area = (0, 0, round(layout.width * view.scale), round(layout.height * view.scale))
    scaled = pygame.transform.scale(_heat_grid(heatmap), size)
    surface.blit(scaled, view.to_pixels((0, 0)), area=room_area)


def _heat_grid(heatmap: Heatmap) -> pygame.Surface:
    """One pixel per cell, transparent where no force was recorded."""
    grid = pygame.Surface((heatmap.columns, heatmap.rows), pygame.SRCALPHA)
    hottest = heatmap.hottest
    for column, forces in enumerate(heatmap.cells):
        for row, force in enumerate(forces):
            if force > 0:
                grid.set_at((column, row), _blend(WHITE, RED, sqrt(force / hottest)))
    return grid
