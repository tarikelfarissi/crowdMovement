from functools import cache
from math import sqrt
from typing import NamedTuple

import pygame

from crowdmovement.geometry import Edge, Polygon, Vec, add, dot, scale, sub, vertices
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation
from crowdmovement.view import View


class Color(NamedTuple):
    red: int
    green: int
    blue: int


WHITE = Color(255, 255, 255)
BLACK = Color(0, 0, 0)
GREY = Color(100, 100, 100)
RED = Color(255, 0, 0)
DARK_RED = Color(200, 0, 0)
CLEAR = pygame.Color(0, 0, 0, 0)
WALL_THICKNESS = 0.1  # m
OUTLINE_WIDTH = 2  # px
TEXT_SIZE = 1 / 30  # of the surface height


def _blend(start: Color, end: Color, t: float) -> Color:
    """start at t = 0, end at t = 1."""
    return Color(*(a + int((b - a) * t) for a, b in zip(start, end, strict=True)))


def draw_frame(surface: pygame.Surface, simulation: Simulation) -> View:
    """The people while the run lasts, then the heatmap they left, outlining whoever is still inside.

    Returns where the room landed on the surface.
    """
    layout = simulation.layout
    view = View.fit(surface.get_size(), (layout.width, layout.height))
    surface.fill(WHITE)
    if simulation.is_over:
        draw_heatmap(surface, view, simulation.heatmap, layout)
        draw_outlines(surface, view, simulation.people)
    else:
        draw_people(surface, view, simulation.people)
    draw_room(surface, view, layout)
    return view


def draw_status(surface: pygame.Surface, lines: list[str]) -> None:
    """The lines centered in the top margin, which the room never takes."""
    width, height = surface.get_size()
    lettering = font(round(height * TEXT_SIZE))
    texts = [lettering.render(line, True, BLACK) for line in lines]
    margin = height * (1 - View.FILL) / 2
    top = (margin - sum(text.get_height() for text in texts)) / 2
    for text in texts:
        surface.blit(text, ((width - text.get_width()) / 2, top))
        top += text.get_height()


@cache
def font(size: int) -> pygame.font.Font:
    """The default font at a size in px, loaded once."""
    return pygame.font.Font(None, size)


def draw_room(surface: pygame.Surface, view: View, layout: Layout) -> None:
    """Every wall as a band behind it, away from the people, so a body pressed into it looks flush."""
    for polygon in layout.polygons:
        for band in _wall_bands(polygon):
            pygame.draw.polygon(surface, BLACK, [view.to_pixels(corner) for corner in band])


def _wall_bands(polygon: Polygon) -> list[list[Vec]]:
    """The corners of each wall thickened behind it, joined to the edges on either side."""
    edges = [*polygon.walls, *polygon.doors]
    ending_at = {edge.end: edge for edge in edges}
    starting_at = {edge.start: edge for edge in edges}
    return [
        [
            wall.start,
            wall.end,
            _behind(wall.end, wall, starting_at[wall.end]),
            _behind(wall.start, ending_at[wall.start], wall),
        ]
        for wall in polygon.walls
    ]


def _behind(corner: Vec, before: Edge, after: Edge) -> Vec:
    """Where the lines of both edges cross once moved WALL_THICKNESS away from the people."""
    shift = WALL_THICKNESS / (1 + dot(before.normal, after.normal))
    return sub(corner, scale(shift, add(before.normal, after.normal)))


def draw_people(surface: pygame.Surface, view: View, people: list[Person]) -> None:
    for person in people:
        pygame.draw.circle(
            surface,
            _blend(GREY, DARK_RED, min(person.stress, 1)),
            view.to_pixels(person.position),
            person.radius * view.scale,
        )


def draw_outlines(surface: pygame.Surface, view: View, people: list[Person]) -> None:
    for person in people:
        pygame.draw.circle(
            surface,
            BLACK,
            view.to_pixels(person.position),
            person.radius * view.scale,
            OUTLINE_WIDTH,
        )


def draw_heatmap(surface: pygame.Surface, view: View, heatmap: Heatmap, layout: Layout) -> None:
    """Paint every cell with heat on the floor of the room, leaving the rest untouched."""
    cell_pixels = heatmap.CELL_SIZE * view.scale
    size = (round(heatmap.columns * cell_pixels), round(heatmap.rows * cell_pixels))
    heat = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    heat.blit(pygame.transform.scale(_heat_grid(heatmap), size), view.to_pixels((0, 0)))
    heat.blit(_floor(surface.get_size(), view, layout), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(heat, (0, 0))


def _floor(size: tuple[int, int], view: View, layout: Layout) -> pygame.Surface:
    """Opaque white inside the room and out of the obstacles, transparent elsewhere."""
    floor = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(floor, WHITE, [view.to_pixels(v) for v in vertices(layout.room)])
    for obstacle in layout.obstacles:
        pygame.draw.polygon(floor, CLEAR, [view.to_pixels(v) for v in vertices(obstacle)])
    return floor


def _heat_grid(heatmap: Heatmap) -> pygame.Surface:
    """One pixel per cell, transparent where no force was recorded."""
    grid = pygame.Surface((heatmap.columns, heatmap.rows), pygame.SRCALPHA)
    hottest = heatmap.hottest
    for column, forces in enumerate(heatmap.cells):
        for row, force in enumerate(forces):
            if force > 0:
                grid.set_at((column, row), _blend(WHITE, RED, sqrt(force / hottest)))
    return grid
