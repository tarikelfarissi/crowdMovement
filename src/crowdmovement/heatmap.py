from crowdmovement import layout
from crowdmovement.contact import Contact
from crowdmovement.geometry import norm

cell_size = 5  # heatmap cell side (cm)


def new_heatmap() -> list[list[float]]:
    return [
        [0.0 for _ in range((layout.room_height + 2 * layout.exit_width) // cell_size)]
        for _ in range(layout.room_width // cell_size)
    ]


def record_contacts(heatmap: list[list[float]], contacts: list[Contact]) -> None:
    for contact in contacts:
        x, y = contact.point
        heatmap[int(x / cell_size)][int(y / cell_size)] += norm(contact.force)
