from math import sqrt

import pygame

from crowdmovement.heatmap import Heatmap, cell_size, margin
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation
from crowdmovement.view import View

# TODO evaluate Dear PyGui for rendering
white = (255, 255, 255)
black = (0, 0, 0)
blue = (0, 0, 200)
wall_width = 3  # px
obstacle_width = 5  # px


def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(100 * stress), 100)
    return (100 + level, 100 - level, 100 - level)


def heat_color(force: float, hottest: float) -> tuple[int, int, int]:
    """From white to red at the hottest cell, on a square-root scale."""
    level = int(255 * sqrt(force / hottest))
    return (255, 255 - level, 255 - level)


def draw_frame(surface: pygame.Surface, simulation: Simulation) -> None:
    """The people while anyone is inside, then the heatmap they left."""
    layout = simulation.layout
    view = View.fit(surface.get_size(), (layout.width, layout.height))
    surface.fill(white)
    if simulation.is_over:
        draw_heatmap(surface, view, simulation.heatmap)
    else:
        draw_people(surface, view, simulation.people)
    draw_room(surface, view, layout)


def draw_room(surface: pygame.Surface, view: View, layout: Layout) -> None:
    for wall in layout.room.walls:
        pygame.draw.line(
            surface, black, view.to_pixels(wall.start), view.to_pixels(wall.end), wall_width
        )
    for polygon in layout.obstacles:
        for wall in polygon.walls:
            pygame.draw.line(
                surface, blue, view.to_pixels(wall.start), view.to_pixels(wall.end), obstacle_width
            )


def draw_people(surface: pygame.Surface, view: View, people: list[Person]) -> None:
    for person in people:
        pygame.draw.circle(
            surface,
            stress_color(person.stress),
            view.to_pixels(person.position),
            person.radius * view.scale,
        )


def draw_heatmap(surface: pygame.Surface, view: View, heatmap: Heatmap) -> None:
    """Paint every cell with heat, leaving the others untouched."""
    hottest = max(map(max, heatmap.cells))
    if hottest == 0:
        return
    columns, rows = len(heatmap.cells), len(heatmap.cells[0])
    cells = pygame.Surface((columns, rows), pygame.SRCALPHA)
    for column, forces in enumerate(heatmap.cells):
        for row, force in enumerate(forces):
            if force > 0:
                cells.set_at((column, row), heat_color(force, hottest))
    cell_pixels = cell_size * view.scale
    size = (round(columns * cell_pixels), round(rows * cell_pixels))
    surface.blit(pygame.transform.scale(cells, size), view.to_pixels((-margin, -margin)))
