import pygame

from crowdmovement import parameters as params
from crowdmovement.render import draw_frame
from crowdmovement.simulation import Simulation

window_size = (1920, 1080)
fps = int(1 / params.dt)


def game_loop() -> Simulation:
    pygame.init()
    window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    simulation = Simulation()
    if len(simulation.people) < params.people_count:
        print(f"Placed only {len(simulation.people)} of {params.people_count} people")
    while not any(event.type == pygame.QUIT for event in pygame.event.get()):
        draw_frame(window, simulation)
        if not simulation.is_over:
            simulation.step()
        pygame.display.update()
        clock.tick(fps)
    print(f"Evacuation time: {simulation.steps * params.dt:g} s")
    pygame.quit()
    return simulation


def main() -> None:
    game_loop()


if __name__ == "__main__":
    main()
