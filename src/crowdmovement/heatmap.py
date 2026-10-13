from math import ceil

from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import Contact
from crowdmovement.geometry import norm

cell_size = 5  # heatmap cell side (cm)
margin = params.distance_outside  # people stay up to this far past a door


def new_heatmap() -> list[list[float]]:
    """Cell [0][0] starts at (-margin, -margin)."""
    columns = ceil((layout.room_width + 2 * margin) / cell_size)
    rows = ceil((layout.room_height + 2 * margin) / cell_size)
    return [[0.0 for _ in range(rows)] for _ in range(columns)]


def record_contacts(heatmap: list[list[float]], contacts: list[Contact]) -> None:
    for contact in contacts:
        x, y = contact.point
        column = int((x + margin) / cell_size)
        row = int((y + margin) / cell_size)
        heatmap[column][row] += norm(contact.force) * params.dt
