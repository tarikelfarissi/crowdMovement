from crowdmovement import parameters as params
from crowdmovement.contact import in_contact
from crowdmovement.geometry import (
    Polygon,
    closest_point,
    nearest_edge,
    signed_distance,
    squared_distance,
)
from crowdmovement.layout import Layout
from crowdmovement.person import Person


def overlaps(person: Person, polygon: Polygon) -> bool:
    """Whether the body touches the polygon or stands on its side away from the people."""
    position = person.position
    edge = nearest_edge(position, [*polygon.walls, *polygon.doors])
    if signed_distance(position, edge) <= 0:
        return True
    return squared_distance(position, closest_point(position, edge)) < person.radius * person.radius


def is_clear(person: Person, placed: list[Person], layout: Layout) -> bool:
    """Whether the person overlaps nobody, neither the room nor any obstacle."""
    if any(in_contact(person, other) for other in placed):
        return False
    return not any(overlaps(person, polygon) for polygon in (layout.room, *layout.obstacles))


def place_people(layout: Layout, crowd_size: int) -> list[Person]:
    """Place the crowd at random where it fits, giving up after too many failures in a row."""
    placed: list[Person] = []
    failures = 0
    while len(placed) < crowd_size and failures < params.max_placement_failures:
        person = Person.random(layout.width, layout.height)
        if is_clear(person, placed, layout):
            placed.append(person)
            failures = 0
        else:
            failures += 1
    return placed
