from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import norm

cell_size = 5  # collision grid cell side (cm)


def new_collision_grid() -> list[list[float]]:
    return [
        [0.0 for _ in range((params.room_height + 2 * params.exit_width) // cell_size)]
        for _ in range(params.room_width // cell_size)
    ]


def record_collisions(collision_grid: list[list[float]], contacts: list[Contact]) -> None:
    for contact in contacts:
        x, y = contact.point
        collision_grid[int(x / cell_size)][int(y / cell_size)] += norm(contact.force)
