from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import in_contact
from crowdmovement.geometry import (
    closest_point,
    is_point_in_polygon,
    signed_distance,
    squared_distance,
)
from crowdmovement.person import Person


def is_clear(person: Person, placed: list[Person]) -> bool:
    """Whether the person overlaps nobody and keeps clear of every obstacle."""
    if any(in_contact(person, other) for other in placed):
        return False
    for polygon in layout.obstacles:
        if is_point_in_polygon(person.position, polygon):
            return False
        for wall in polygon.walls:
            # The wall is never closer than its line
            if abs(signed_distance(person.position, wall)) > person.radius:
                continue
            closest = closest_point(person.position, wall)
            if squared_distance(person.position, closest) <= person.radius * person.radius:
                return False
    return True


def place_people() -> list[Person]:
    initial_placement: list[Person] = []
    error_count = 0
    reset_count = 0
    while len(initial_placement) < params.people_count:
        if error_count >= params.max_placement_failures:
            if reset_count >= params.max_placement_resets:
                break
            reset_count += 1
            error_count = 0
            initial_placement = []
        person = Person.random(layout.room_width, layout.room_height)
        if is_clear(person, initial_placement):
            initial_placement.append(person)
            error_count = 0
        else:
            error_count += 1
    print(f"Initialization completed: {len(initial_placement)} people of {params.people_count}")
    return initial_placement
