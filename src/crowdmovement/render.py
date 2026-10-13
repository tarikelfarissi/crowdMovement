import pygame

from crowdmovement import layout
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
    level = min(int(100 * stress), 100)
    return (100 + level, 100 - level, 100 - level)


def draw_room(surface: pygame.Surface) -> None:
    view = View.fit(surface.get_size(), room_size)
    surface.fill(white)
    for wall in layout.room.walls:
        pygame.draw.line(
            surface, black, view.to_pixels(wall.start), view.to_pixels(wall.end), wall_width
        )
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
