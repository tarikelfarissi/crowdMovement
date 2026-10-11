import pygame

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.geometry import Segment
from crowdmovement.person import Person
from crowdmovement.view import View

# TODO evaluate Dear PyGui for rendering
white = (255, 255, 255)
black = (0, 0, 0)
blue = (0, 0, 200)
wall_width = 3  # px
obstacle_width = 5  # px
room_size = (layout.room_width, layout.room_height)


def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(255 * stress / params.max_stress), 255)
    return (level // 2, level, level // 5)


def draw_room(surface: pygame.Surface) -> None:
    view = View.fit(surface.get_size(), room_size)
    surface.fill(white)
    width, height = room_size
    # The exit is a gap in the middle of the bottom wall
    gap_left = (width - layout.exit_width) / 2
    gap_right = (width + layout.exit_width) / 2
    walls: list[Segment] = [
        ((0, 0), (width, 0)),
        ((0, 0), (0, height)),
        ((width, 0), (width, height)),
        ((0, height), (gap_left, height)),
        ((gap_right, height), (width, height)),
    ]
    for start, end in walls:
        pygame.draw.line(surface, black, view.to_pixels(start), view.to_pixels(end), wall_width)
    for polygon in layout.obstacles:
        for wall in polygon.walls:
            pygame.draw.line(
                surface, blue, view.to_pixels(wall.start), view.to_pixels(wall.end), obstacle_width
            )


def draw_people(surface: pygame.Surface, people: list[Person]) -> None:
    view = View.fit(surface.get_size(), room_size)
    for person in people:
        pygame.draw.circle(
            surface,
            stress_color(person.stress),
            view.to_pixels(person.position),
            person.radius * view.scale,
        )
