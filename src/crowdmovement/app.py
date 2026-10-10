import pygame

from crowdmovement import parameters as params
from crowdmovement.collisions import new_collision_grid, record_collisions
from crowdmovement.person import Person
from crowdmovement.simulation import Simulation, place_people

screen_width, screen_height = 1920, 1080
fps = int(1 / params.dt)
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
        if not person.is_outside:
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


def game_loop() -> tuple[Simulation, list[list[float]]]:
    pygame.init()
    window = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    simulation = Simulation(place_people())
    collision_grid = new_collision_grid()
    running = True
    while running and simulation.anyone_remaining:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        draw_room(window)
        draw_people(window, simulation.people)
        record_collisions(collision_grid, simulation.step())
        pygame.display.update()
        clock.tick(fps)
    pygame.quit()
    return simulation, collision_grid


# Console-script entry point: its return value goes to sys.exit, so it must return None
def main() -> None:
    game_loop()


if __name__ == "__main__":
    main()
