import pygame

from crowdmovement import parameters as params
from crowdmovement.collisions import new_collision_grid, record_collisions
from crowdmovement.placement import place_people
from crowdmovement.render import draw_people, draw_room
from crowdmovement.simulation import Simulation

window_size = (1920, 1080)
fps = int(1 / params.dt)


def game_loop() -> tuple[Simulation, list[list[float]]]:
    pygame.init()
    window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    simulation = Simulation(place_people())
    collision_grid = new_collision_grid()
    while not simulation.is_over:
        if any(event.type == pygame.QUIT for event in pygame.event.get()):
            break
        draw_room(window)
        draw_people(window, simulation.people)
        record_collisions(collision_grid, simulation.step())
        pygame.display.update()
        clock.tick(fps)
    pygame.quit()
    return simulation, collision_grid


def main() -> None:
    game_loop()


if __name__ == "__main__":
    main()
