import pygame

from crowdmovement import parameters as params
from crowdmovement.render import draw_frame
from crowdmovement.simulation import Simulation

fps = int(1 / params.dt)


def main() -> None:
    pygame.init()
    window = pygame.display.set_mode((0, 0), pygame.RESIZABLE)
    pygame.display.set_caption("crowdMovement")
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
    elapsed = simulation.steps * params.dt
    if simulation.people:
        print(f"{len(simulation.people)} people still inside after {elapsed:g} s")
    else:
        print(f"Evacuation time: {elapsed:g} s")
    pygame.quit()


if __name__ == "__main__":
    main()
