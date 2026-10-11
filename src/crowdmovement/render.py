import pygame

from crowdmovement import parameters as params
from crowdmovement.geometry import Vec
from crowdmovement.person import Person

screen_width, screen_height = 1920, 1080
white = (255, 255, 255)
black = (0, 0, 0)
blue = (0, 0, 200)

# The room spans 6/8 of the screen width, keeps its proportions and sits in the middle;
# the bands around it are free for the UI
_scale = (screen_width * 6 // 8) / params.room_width
room_rect = pygame.Rect(0, 0, round(params.room_width * _scale), round(params.room_height * _scale))
room_rect.center = (screen_width // 2, screen_height // 2)


def to_screen(point: Vec) -> tuple[int, int]:
    x, y = point
    return (int(x * _scale + room_rect.left), int(y * _scale + room_rect.top))


def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(stress * 255 // params.max_stress), 255)
    return (level // 2, level, level // 5)


def draw_room(surface: pygame.Surface) -> None:
    surface.fill(white)
    exit_left = to_screen(((params.room_width - params.exit_width) / 2, params.room_height))
    exit_right = to_screen(((params.room_width + params.exit_width) / 2, params.room_height))
    pygame.draw.line(surface, black, room_rect.topleft, room_rect.bottomleft, 3)
    pygame.draw.line(surface, black, room_rect.topleft, room_rect.topright, 3)
    pygame.draw.line(surface, black, room_rect.topright, room_rect.bottomright, 3)
    pygame.draw.line(surface, black, room_rect.bottomleft, exit_left, 3)
    pygame.draw.line(surface, black, exit_right, room_rect.bottomright, 3)
    for polygon in params.obstacles:
        for start, end in polygon:
            pygame.draw.line(surface, blue, to_screen(start), to_screen(end), 5)


def draw_people(surface: pygame.Surface, people: list[Person]) -> None:
    for person in people:
        pygame.draw.circle(
            surface,
            stress_color(person.stress),
            to_screen(person.position),
            int(person.radius) * _scale,
        )
