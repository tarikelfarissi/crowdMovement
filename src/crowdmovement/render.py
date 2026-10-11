import pygame

from crowdmovement import parameters as params
from crowdmovement.geometry import Segment, Vec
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
    width, height = params.room_width, params.room_height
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
        pygame.draw.line(surface, black, to_screen(start), to_screen(end), 3)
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
