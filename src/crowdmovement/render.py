import pygame

from crowdmovement import parameters as params
from crowdmovement.geometry import Segment
from crowdmovement.person import Person
from crowdmovement.view import View

# TODO evaluate Dear PyGui for rendering
white = (255, 255, 255)
black = (0, 0, 0)
blue = (0, 0, 200)


def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(stress * 255 // params.max_stress), 255)
    return (level // 2, level, level // 5)


def draw_room(surface: pygame.Surface) -> None:
    view = View.fit(surface.get_size())
    surface.fill(white)
    width, height = params.room_width, params.room_height
    # The exit is a gap in the middle of the bottom wall
    gap_left = (width - params.exit_width) / 2
    gap_right = (width + params.exit_width) / 2
    walls: list[Segment] = [
        ((0, 0), (width, 0)),
        ((0, 0), (0, height)),
        ((width, 0), (width, height)),
        ((0, height), (gap_left, height)),
        ((gap_right, height), (width, height)),
    ]
    for start, end in walls:
        pygame.draw.line(surface, black, view.to_screen(start), view.to_screen(end), 3)
    for polygon in params.obstacles:
        for start, end in polygon:
            pygame.draw.line(surface, blue, view.to_screen(start), view.to_screen(end), 5)


def draw_people(surface: pygame.Surface, people: list[Person]) -> None:
    view = View.fit(surface.get_size())
    for person in people:
        pygame.draw.circle(
            surface,
            stress_color(person.stress),
            view.to_screen(person.position),
            int(person.radius) * view.scale,
        )
