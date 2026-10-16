from crowdmovement import layout
from crowdmovement import parameters as params
from crowdmovement.contact import in_contact
from crowdmovement.person import Person
from crowdmovement.walls import overlaps_obstacle


def is_clear(person: Person, placed: list[Person]) -> bool:
    """Whether the person overlaps nobody and keeps clear of every obstacle."""
    if any(in_contact(person, other) for other in placed):
        return False
    return not any(overlaps_obstacle(person, obstacle) for obstacle in layout.obstacles)


def place_people() -> list[Person]:
    initial_placement: list[Person] = []
    error_count = 0
    while len(initial_placement) < params.people_count:
        if error_count >= params.max_placement_failures:
            break
        person = Person.random(layout.room_width, layout.room_height)
        if is_clear(person, initial_placement):
            initial_placement.append(person)
            error_count = 0
        else:
            error_count += 1
    print(f"Initialization completed: {len(initial_placement)} people of {params.people_count}")
    return initial_placement
