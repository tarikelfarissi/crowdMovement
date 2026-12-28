from collections.abc import Sequence
from functools import cache
from itertools import pairwise
from math import sqrt
from typing import NamedTuple

import pygame

from crowdmovement.geometry import Edge, Polygon
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation
from crowdmovement.view import View


class Color(NamedTuple):
    red: int
    green: int
    blue: int


BACKGROUND = Color(12, 14, 25)
FOREGROUND = Color(204, 212, 230)  # walls and text
# Blue, purple, red, orange, yellow, nearly white, from calm to the most pressed
HEAT = [
    (0.0, Color(78, 98, 148)),
    (0.1, Color(112, 76, 146)),
    (0.33, Color(206, 58, 94)),
    (0.6, Color(249, 128, 52)),
    (0.84, Color(255, 204, 88)),
    (1.0, Color(255, 247, 212)),
]
FLOOR_HEAT = [(0.0, BACKGROUND), *HEAT[1:]]
OPAQUE = pygame.Color(255, 255, 255)
CLEAR = pygame.Color(0, 0, 0, 0)
WALL_THICKNESS = 1 / 100  # of the surface height
OUTLINE_WIDTH = 2  # px
TEXT_SIZE = 1 / 30  # of the surface height
FULL_STRESS = 3000  # N, gives a person the brightest color in a crowd of 100


def _blend(start: Color, end: Color, t: float) -> Color:
    """start at t = 0, end at t = 1."""
    return Color(*(a + int((b - a) * t) for a, b in zip(start, end, strict=True)))


def _heat_color(heat: float, scale: list[tuple[float, Color]]) -> Color:
    """The color of a heat between the two nearest steps of the scale, the last one above 1."""
    for (low, start), (high, end) in pairwise(scale):
        if heat <= high:
            return _blend(start, end, (heat - low) / (high - low))
    return scale[-1][1]


def draw_frame(
    surface: pygame.Surface,
    simulation: Simulation,
    heatmap: Heatmap,
    crowd_size: int,
    leaving: Sequence[Person] = (),
) -> View:
    """The people while the run lasts, then the heatmap they left, outlining whoever is still inside.

    Returns where the room landed on the surface.
    """
    layout = simulation.layout
    view = View.fit(surface.get_size(), (layout.width, layout.height))
    surface.fill(BACKGROUND)
    if simulation.is_over:
        draw_heatmap(surface, view, heatmap, layout)
        draw_outlines(surface, view, simulation.people)
    else:
        draw_people(surface, view, [*simulation.people, *leaving], crowd_size)
    draw_room(surface, view, layout)
    return view


def draw_status(surface: pygame.Surface, lines: list[str]) -> None:
    """The lines centered in the top margin, which the room never takes."""
    width, height = surface.get_size()
    lettering = font(round(height * TEXT_SIZE))
    texts = [lettering.render(line, True, FOREGROUND) for line in lines]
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
    thickness = surface.get_height() * WALL_THICKNESS / view.scale  # m
    for polygon in layout.polygons:
        for band in _wall_bands(polygon, thickness):
            pygame.draw.polygon(surface, FOREGROUND, [view.to_pixels(corner) for corner in band])


def _wall_bands(polygon: Polygon, thickness: float) -> list[list[complex]]:
    """The corners of each wall thickened behind it, joined to the edges on either side."""
    edges = polygon.edges
    neighbours = zip(edges[-1:] + edges[:-1], edges, edges[1:] + edges[:1], strict=True)
    return [
        [
            wall.start,
            after.start,
            _behind(after.start, wall, after, thickness),
            _behind(wall.start, before, wall, thickness),
        ]
        for before, wall, after in neighbours
        if not wall.is_door
    ]


def _behind(corner: complex, before: Edge, after: Edge, thickness: float) -> complex:
    """Where the lines of both edges cross once moved by the thickness away from the people."""
    turn = after.direction / before.direction
    shift = thickness / (1 + turn.real)
    return corner - shift * (before.normal + after.normal)


def draw_people(surface: pygame.Surface, view: View, people: list[Person], crowd_size: int) -> None:
    # A crowd 100 times bigger is 10 times deeper at the door, so it pushes 10 times harder
    full_stress = FULL_STRESS * max(1, sqrt(crowd_size / 100))
    for person in people:
        pygame.draw.circle(
            surface,
            _heat_color(person.stress / full_stress, HEAT),
            view.to_pixels(person.position),
            person.radius * view.scale,
        )


def draw_outlines(surface: pygame.Surface, view: View, people: list[Person]) -> None:
    """Everyone as a dark ring, to stand out on the bright cells where a crowd jams."""
    for person in people:
        pygame.draw.circle(
            surface,
            BACKGROUND,
            view.to_pixels(person.position),
            person.radius * view.scale,
            OUTLINE_WIDTH,
        )


def draw_heatmap(surface: pygame.Surface, view: View, heatmap: Heatmap, layout: Layout) -> None:
    """Paint every cell with heat on the floor of the room, leaving the rest untouched."""
    cell_pixels = heatmap.CELL_SIZE * view.scale
    size = (round(heatmap.columns * cell_pixels), round(heatmap.rows * cell_pixels))
    heat = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    heat.blit(pygame.transform.scale(_heat_grid(heatmap.blurred()), size), view.to_pixels(0j))
    heat.blit(_floor(surface.get_size(), view, layout), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(heat, (0, 0))


def _floor(size: tuple[int, int], view: View, layout: Layout) -> pygame.Surface:
    """Opaque inside the room and out of the obstacles, transparent elsewhere."""
    floor = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(floor, OPAQUE, [view.to_pixels(edge.start) for edge in layout.room.edges])
    for obstacle in layout.obstacles:
        pygame.draw.polygon(floor, CLEAR, [view.to_pixels(edge.start) for edge in obstacle.edges])
    return floor


def _heat_grid(heatmap: Heatmap) -> pygame.Surface:
    """One pixel per cell, transparent where no force was recorded."""
    grid = pygame.Surface((heatmap.columns, heatmap.rows), pygame.SRCALPHA)
    hottest = heatmap.hottest
    for column, forces in enumerate(heatmap.cells):
        for row, force in enumerate(forces):
            if force > 0:
                grid.set_at((column, row), _heat_color(sqrt(force / hottest), FLOOR_HEAT))
    return grid
