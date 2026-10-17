from crowdmovement import parameters as params
from crowdmovement.contact import in_contact, nearest_wall
from crowdmovement.geometry import Polygon, is_point_in_polygon
from crowdmovement.layout import Layout
from crowdmovement.person import Person


def overlaps_obstacle(person: Person, obstacle: Polygon) -> bool:
    """Whether the body touches the obstacle or stands inside it."""
    if is_point_in_polygon(person.position, obstacle):
        return True
    return nearest_wall(person, obstacle) is not None


def is_clear(person: Person, placed: list[Person], obstacles: list[Polygon]) -> bool:
    """Whether the person overlaps nobody and keeps clear of every obstacle."""
    if any(in_contact(person, other) for other in placed):
        return False
    return not any(overlaps_obstacle(person, obstacle) for obstacle in obstacles)


def place_people(layout: Layout, crowd_size: int) -> list[Person]:
    """Place the crowd at random where it fits, giving up after too many failures in a row."""
    placed: list[Person] = []
    failures = 0
    while len(placed) < crowd_size and failures < params.max_placement_failures:
        person = Person.random(layout.width, layout.height)
        if is_clear(person, placed, layout.obstacles):
            placed.append(person)
            failures = 0
        else:
            failures += 1
    return placed
