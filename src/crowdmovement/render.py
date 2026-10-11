import pygame

from crowdmovement import parameters as params
from crowdmovement.person import Person

screen_width, screen_height = 1920, 1080
white = (255, 255, 255)
black = (0, 0, 0)
blue = (0, 0, 200)


def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(stress * 255 // params.max_stress), 255)
    return (level // 2, level, level // 5)


def draw_room(surface: pygame.Surface) -> None:
    surface.fill(white)
    pygame.draw.line(
        surface,
        black,
        (screen_width // 8, screen_height // 8),
        (screen_width // 8, screen_height - screen_height // 8),
        3,
    )
    pygame.draw.line(
        surface,
        black,
        (screen_width // 8, screen_height // 8),
        (screen_width - screen_width // 8, screen_height // 8),
        3,
    )
    pygame.draw.line(
        surface,
        black,
        (screen_width - screen_width // 8, screen_height // 8),
        (screen_width - screen_width // 8, screen_height - screen_height // 8),
        3,
    )
    pygame.draw.line(
        surface,
        black,
        (screen_width // 8, screen_height - screen_height // 8),
        (
            screen_width // 2
            - (params.exit_width * screen_height * 6 / 8 / params.room_height) / 2,
            screen_height - screen_height // 8,
        ),
        3,
    )
    pygame.draw.line(
        surface,
        blue,
        (
            screen_width // 2 + (params.exit_width * screen_width * 6 / 8 / params.room_width) // 2,
            screen_height - screen_height // 8,
        ),
        (screen_width - screen_width // 8, screen_height - screen_height // 8),
        3,
    )
    for polygon in params.obstacles:
        for seg in polygon:
            (a_x, a_y), (b_x, b_y) = seg
            pygame.draw.line(
                surface,
                blue,
                (
                    (int(a_x * screen_width * 6 / 8 / params.room_width + screen_width / 8)),
                    int(a_y * (screen_height * 6 / 8) / params.room_height + screen_height / 8),
                ),
                (
                    (int(b_x * screen_width * 6 / 8 / params.room_width + screen_width / 8)),
                    int(b_y * (screen_height * 6 / 8) / params.room_height + screen_height / 8),
                ),
                5,
            )


def draw_people(surface: pygame.Surface, people: list[Person]) -> None:
    for person in people:
        x, y = person.position
        pygame.draw.circle(
            surface,
            stress_color(person.stress),
            (
                int(x * screen_width * 6 / 8 / params.room_width + screen_width / 8),
                int(y * (screen_height * 6 / 8) / params.room_height + screen_height / 8),
            ),
            int(person.radius) * screen_width / params.room_width * 6 / 8,
        )
