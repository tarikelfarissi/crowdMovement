from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import contact_point, in_contact
from crowdmovement.geometry import Polygon, is_point_in_polygon
from crowdmovement.person import Person


def overlaps_obstacle(person: Person, obstacle: Polygon) -> bool:
    """Whether the body touches the obstacle or stands inside it."""
    if is_point_in_polygon(person.position, obstacle):
        return True
    return any(contact_point(person, wall) is not None for wall in obstacle.walls)


def is_clear(person: Person, placed: list[Person]) -> bool:
    """Whether the person overlaps nobody and keeps clear of every obstacle."""
    if any(in_contact(person, other) for other in placed):
        return False
    return not any(overlaps_obstacle(person, obstacle) for obstacle in layout.obstacles)


def place_people() -> list[Person]:
    """Place people at random where they fit, giving up after too many failures in a row."""
    placed: list[Person] = []
    failures = 0
    while len(placed) < params.people_count and failures < params.max_placement_failures:
        person = Person.random(layout.room_width, layout.room_height)
        if is_clear(person, placed):
            placed.append(person)
            failures = 0
        else:
            failures += 1
    return placed
