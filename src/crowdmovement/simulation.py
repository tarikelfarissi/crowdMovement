import random as rd
from cmath import phase
from dataclasses import dataclass
from math import cos, sin, sqrt

import pygame

type Point = tuple[float, float] | list[float]  # positions are tuples, segment endpoints are lists
type Segment = list[list[float]]  # [[a_x, a_y], [b_x, b_y]]
type Polygon = list[Segment]
type Vec = tuple[float, float]  # what the helpers return

screen_width, screen_height = 1920, 1080

# Tunable scenario parameters
people_count = 100
room_width = 1000
room_height = int(room_width / 1920 * 1080)
mean_mass = 70  # kg
mean_diameter = 50  # cm

# Simulation parameters (avoid changing unless tuning)
dt = 0.01  # time step (s)
mean_radius = mean_diameter / 2
radius_spread = mean_radius / 10
max_speed = mean_diameter * 5
max_stress = 100
wall_damping = 0.5
people_damping = 0.98
overspeed_factor = 0.7
wall_stress = 0.01
people_stress = 0.006
stress_decay = 1.0
push_force = 8
ray_offset = room_height / 30
obstacles: list[Polygon] = [
    [
        [[400, 140], [600, 140]],
        [[400, 140], [400, 280]],
        [[600, 140], [600, 280]],
        [[400, 280], [600, 280]],
    ]
]


# Exits
exit_width = room_height // 2
exits = [(room_width / 2, room_height + exit_width, 1)]
exit_attraction = 1

# Display and results
fps = int(1 / dt)
cell_size = 5  # collision grid cell side (cm)
white = (255, 255, 255)
black = (0, 0, 0)
blue = (0, 0, 200)


class Person:
    def __init__(self, velocity: Vec, position: Point, stress: float, radius: float) -> None:
        self.velocity = velocity
        self.position = position
        self.stress = stress
        self.radius = radius
        self.mass = mass_from_radius(radius)
        self.is_outside = False


# Vector and geometry helpers


def mass_from_radius(radius: float) -> float:
    return ((radius / mean_radius) ** 2) * mean_mass


def speed(person: Person) -> float:
    v_x, v_y = person.velocity
    return sqrt(v_x**2 + v_y**2)


def distance(a: Point, b: Point) -> float:
    a_x, a_y = a
    b_x, b_y = b
    return sqrt((a_x - b_x) ** 2 + (a_y - b_y) ** 2)


def dot(a: Point, b: Point) -> float:
    a_x, a_y = a
    b_x, b_y = b
    return b_x * a_x + a_y * b_y


# Cross product: 3D inputs, returns the x and y components
def cross_xy(a_3d: tuple[float, float, float], b_3d: tuple[float, float, float]) -> Vec:
    a_x, a_y, a_z = a_3d
    b_x, b_y, b_z = b_3d
    return (a_y * b_z - b_y * a_z, a_z * b_x - b_z * a_x)


def add(a: Point, b: Point) -> Vec:
    a_x, a_y = a
    b_x, b_y = b
    return (a_x + b_x, a_y + b_y)


# Angle between the horizontal axis and the segment
def angle(seg: Segment) -> float:
    [[a_x, a_y], [b_x, b_y]] = seg
    return phase(complex(b_x - a_x, b_y - a_y))


def sub(a: Point, b: Point) -> Vec:
    return add(a, scale(-1, b))


def scale(k: float, a: Point) -> Vec:
    x, y = a
    return (k * x, k * y)


def segment_length(seg: Segment) -> float:
    [[a_x, a_y], [b_x, b_y]] = seg
    return distance((a_x, a_y), (b_x, b_y))


# Signed distance from seg[0] to the projection of pt onto the segment's line
def project_scalar(pt: Point, seg: Segment) -> float:
    theta = angle(seg)
    direction = (cos(theta), sin(theta))
    offset = sub(pt, seg[0])
    return dot(direction, offset)


def project_point(pt: Point, seg: Segment) -> Vec:
    theta = angle(seg)
    direction = (cos(theta), sin(theta))
    offset = sub(pt, seg[0])
    return add(seg[0], scale(dot(direction, offset), direction))


def distance_to_line(pt: Point, seg: Segment) -> float:
    projection = project_point(pt, seg)
    residual = sub(pt, projection)
    return sqrt(dot(residual, residual))


def reflect(pt: Point, seg: Segment) -> Vec:
    projection = project_point(pt, seg)
    residual = sub(pt, projection)
    return add(scale(-1, residual), projection)


def normal_vector(seg: Segment) -> Vec:
    theta = angle(seg)
    return cross_xy((0, 0, 1), (cos(theta), sin(theta), 0))  # normal direction


# Works with any polygon


def is_point_in_polygon(pt: Point, polygon: Polygon) -> bool:
    x, y = pt
    n = len(polygon)
    crossings_v = 0
    crossings_h = 0
    normals = [normal_vector(polygon[i]) for i in range(n)]
    for i in range(n):
        pt0 = (x, -ray_offset)
        pt1 = (x, y)
        # opposite signs: the ray crosses this edge
        if (
            dot(sub(pt0, project_point(pt0, polygon[i])), normals[i])
            * dot(sub(pt1, project_point(pt1, polygon[i])), normals[i])
            < 0
        ):
            crossings_v += 1
        pt0 = (-ray_offset, y)
        # opposite signs: the ray crosses this edge
        if (
            dot(sub(pt0, project_point(pt0, polygon[i])), normals[i])
            * dot(sub(pt1, project_point(pt1, polygon[i])), normals[i])
            < 0
        ):
            crossings_h += 1
    return crossings_v % 2 == 1 and crossings_h % 2 == 1


def is_circle_in_polygon(circle: tuple[Point, float], polygon: Polygon) -> bool:
    center, radius = circle
    (x, y) = center
    return (
        is_point_in_polygon((x + radius, y), polygon)
        or is_point_in_polygon((x - radius, y), polygon)
        or is_point_in_polygon((x, y + radius), polygon)
        or is_point_in_polygon((x, y - radius), polygon)
        or is_point_in_polygon((x, y), polygon)
    )


def place_people() -> list[Person]:
    initial_placement: list[Person] = []
    created_people_count = 0
    error_count = 0
    reset_count = 0
    while reset_count <= 5 and created_people_count < people_count:
        if error_count <= 50:
            # random radius in [mean_radius - radius_spread, mean_radius + radius_spread]
            radius = mean_radius + (2 * rd.random() - 1) * radius_spread
            (a_x, a_y) = (
                rd.random() * (room_width - 2 * radius) + radius,
                rd.random() * (room_height - 2 * radius) + radius,
            )
            person = Person((0, 0), (a_x, a_y), 0, radius)
            valid_position = True
            for other in initial_placement:
                (b_x, b_y) = other.position
                if (b_x - a_x) ** 2 + (b_y - a_y) ** 2 <= (radius + other.radius) ** 2:
                    valid_position = False
            for polygon in obstacles:
                if is_circle_in_polygon(((a_x, a_y), radius), polygon):
                    valid_position = False
                if valid_position:
                    for seg in polygon:
                        along = project_scalar(person.position, seg)
                        if (
                            distance_to_line(person.position, seg) <= person.radius
                            and along >= -1.5 * person.radius
                            and along <= 1.5 * person.radius + segment_length(seg)
                        ):
                            valid_position = False
            if valid_position:
                person.velocity = (
                    (2 * rd.random() - 1) * (max_speed**0.5),
                    (2 * rd.random() - 1) * (max_speed**0.5),
                )
                initial_placement.append(person)
                created_people_count += 1
                error_count = 0
            else:
                error_count += 1
        elif reset_count < 5:
            reset_count += 1
            created_people_count = 0
            error_count = 0
            initial_placement = []
        else:
            reset_count += 1
    if reset_count >= 5:
        print("Initialization succeeded : Only ", created_people_count, " people generated")
    else:
        print("Initialization succeeded")
    return initial_placement


def new_collision_grid() -> list[list[int]]:
    return [
        [0 for _ in range((room_height + 2 * exit_width) // cell_size)]
        for _ in range(room_width // cell_size)
    ]


def record_collisions(collision_grid: list[list[int]], contacts: list[Vec]) -> None:
    for x, y in contacts:
        collision_grid[int(x / cell_size)][int(y / cell_size)] += 1


def bounce_off_people(a: Person, b: Person) -> Vec | None:
    # Changes b's velocity when b enters a's personal space, and returns the contact point
    (a_x, a_y) = a.position
    (b_x, b_y) = b.position
    r_a = a.radius
    r_b = b.radius
    if (b_x - a_x) ** 2 + (b_y - a_y) ** 2 <= (r_b + r_a) ** 2:
        # Personal spaces touch (discs of about 50 cm)
        (a_vx, a_vy) = a.velocity
        (b_vx, b_vy) = b.velocity
        m_a = a.mass
        m_b = b.mass
        collision_angle = phase(complex(b_x - a_x, b_y - a_y))
        # Angle between the x axis and the vector from a to b
        b.velocity = (
            b_vx * people_damping
            + (a_vx + a.stress + 60 + b.stress)
            * cos(collision_angle)
            * push_force
            * dt
            * (m_a / m_b),
            b_vy * people_damping
            + (a_vy + a.stress + 60 + b.stress)
            * sin(collision_angle)
            * push_force
            * dt
            * (m_a / m_b),
        )
        # The angle gives the push its direction and magnitude
        b.stress = b.stress + people_stress * (100 + speed(b))
        return ((a_x + b_x) / 2, (a_y + b_y) / 2)
    return None


def bounce_off_walls(person: Person) -> None:
    (x, y) = person.position
    (v_x, v_y) = person.velocity
    radius = person.radius
    if x < radius:
        v_x = abs(v_x) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        x = radius
    elif x > room_width - radius:
        v_x = -abs(v_x) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        x = room_width - radius
    elif y < radius:
        v_y = abs(v_y) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        y = radius
    elif (
        y > room_height - radius
        and (
            x > room_width / 2 + (exit_width - radius) / 2
            or x < room_width / 2 - (exit_width - radius) / 2
        )
        and not (y > room_height - radius + radius / 5)
    ):
        v_y = -abs(v_y) * wall_damping
        person.stress = person.stress + wall_stress * speed(person)
        y = room_height - radius
    person.velocity = (v_x, v_y)
    person.position = (x, y)


# Whether the person's current trajectory crosses the segment
def will_hit(person: Person, seg: Segment) -> bool:
    elapsed = dt
    hit = False
    normal = normal_vector(seg)
    signed_dists = [dot(sub(person.position, project_point(person.position, seg)), normal)]
    while elapsed < 100 * dt:
        point = add(person.position, scale(elapsed, person.velocity))
        signed_dists.append(dot(sub(point, project_point(point, seg)), normal))
        elapsed += 10 * dt
        if (signed_dists[-1] * signed_dists[-2] < 0) or (
            len(signed_dists) > 2
            and signed_dists[-1] * signed_dists[-3] < 0
            and signed_dists[-2] == 0
        ):
            hit = True
    return hit


def bounce_off_obstacles(person: Person) -> None:
    for polygon in obstacles:
        for seg in polygon:
            theta = angle(seg)
            direction: Segment = [[0, 0], [cos(theta), sin(theta)]]
            along = project_scalar(person.position, seg)
            if (
                distance_to_line(person.position, seg) <= person.radius
                and along >= -person.radius / 1.3
                and along <= person.radius / 1.3 + segment_length(seg)
                and will_hit(person, seg)
            ):
                (v_x, v_y) = reflect(person.velocity, direction)
                person.velocity = (v_x, v_y)


# people are pushed to the left to avoid the obstacle
left_zones: list[Polygon] = [
    [
        [[400 - mean_diameter, 140 - 2 * mean_diameter], [400 - mean_diameter, 140]],
        [[500, 140 - 2 * mean_diameter], [500, 140]],
        [[400 - mean_diameter, 140 - 2 * mean_diameter], [500, 140 - 2 * mean_diameter]],
        [[400, 140], [500, 140]],
    ]
]
# people are pushed to the right
right_zones: list[Polygon] = [
    [
        [[500, 140 - 2 * mean_diameter], [500, 140]],
        [[600 + mean_diameter, 140 - 2 * mean_diameter], [600 + mean_diameter, 140]],
        [[500, 140 - 2 * mean_diameter], [600 + mean_diameter, 140 - 2 * mean_diameter]],
        [[500, 140], [600 + mean_diameter, 140]],
    ]
]
dodge_force = exit_attraction


def avoid_obstacles(person: Person) -> None:
    v_x, v_y = person.velocity
    for zone in left_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x - dodge_force, v_y)
    for zone in right_zones:
        if is_point_in_polygon(person.position, zone):
            person.velocity = (v_x + dodge_force, v_y)


def move_people(people: list[Person]) -> tuple[list[Person], bool]:
    next_people: list[Person] = []
    anyone_remaining = False
    for person in people:
        (x, y) = person.position
        radius = person.radius
        if not (x <= 0 or x >= room_width or y <= 0 or y >= room_height + 2 * mean_diameter):
            # still inside the simulated area
            (v_x, v_y) = person.velocity
            stress = person.stress
            if stress > max_stress:
                stress = max_stress
            if stress >= stress_decay:
                stress -= stress_decay
            next_people.append(
                Person(person.velocity, (x + v_x * dt, y + v_y * dt), stress, radius)
            )
            anyone_remaining = True
        else:
            next_people.append(Person((0, 0), (x, y), 0, radius))
            next_people[-1].is_outside = True  # left the simulated area
    return (next_people, anyone_remaining)


def limit_speed(people: list[Person]) -> None:
    for person in people:
        (v_x, v_y) = person.velocity
        current_speed = speed(person)
        if (current_speed) > max_speed:
            person.velocity = (v_x * overspeed_factor, v_y * overspeed_factor)


def attract_to_exits(people: list[Person]) -> None:
    for exit_x, exit_y, power in exits:
        for person in people:
            (x, y) = person.position
            (v_x, v_y) = person.velocity
            dist = distance((x, y), (exit_x, exit_y)) + 1
            # +1 avoids dividing by zero at the exit
            person.velocity = (
                (exit_x - x) / dist * exit_attraction * power + v_x,
                (exit_y - y) / dist * exit_attraction * power + v_y,
            )


@dataclass
class Simulation:
    people: list[Person]
    anyone_remaining: bool = True
    steps: int = 0

    def step(self) -> list[Vec]:
        """Advance one time step and return the contact points of the collisions."""
        contacts: list[Vec] = []
        attract_to_exits(self.people)
        limit_speed(self.people)
        for person in self.people:
            if not person.is_outside:
                for other in self.people:
                    if person != other and not other.is_outside:
                        contact = bounce_off_people(person, other)
                        if contact is not None:
                            contacts.append(contact)
                bounce_off_walls(person)
                bounce_off_obstacles(person)
                avoid_obstacles(person)
        (self.people, self.anyone_remaining) = move_people(self.people)
        self.steps += 1
        return contacts


def stress_color(stress: float) -> tuple[int, int, int]:
    level = min(int(stress * 255 // max_stress), 255)
    return (level // 2, level, level // 5)


def draw_room(surface: pygame.Surface) -> None:
    surface.fill(white)
    pygame.draw.line(
        surface,
        black,
        (screen_width // 8, screen_height // 8),
        (screen_width // 8, screen_height - screen_height // 8),
        3,
    )
    pygame.draw.line(
        surface,
        black,
        (screen_width // 8, screen_height // 8),
        (screen_width - screen_width // 8, screen_height // 8),
        3,
    )
    pygame.draw.line(
        surface,
        black,
        (screen_width - screen_width // 8, screen_height // 8),
        (screen_width - screen_width // 8, screen_height - screen_height // 8),
        3,
    )
    pygame.draw.line(
        surface,
        black,
        (screen_width // 8, screen_height - screen_height // 8),
        (
            screen_width // 2 - (exit_width * screen_height * 6 / 8 / room_height) / 2,
            screen_height - screen_height // 8,
        ),
        3,
    )
    pygame.draw.line(
        surface,
        blue,
        (
            screen_width // 2 + (exit_width * screen_width * 6 / 8 / room_width) // 2,
            screen_height - screen_height // 8,
        ),
        (screen_width - screen_width // 8, screen_height - screen_height // 8),
        3,
    )
    for polygon in obstacles:
        for seg in polygon:
            [[a_x, a_y], [b_x, b_y]] = seg
            pygame.draw.line(
                surface,
                blue,
                (
                    (int(a_x * screen_width * 6 / 8 / room_width + screen_width / 8)),
                    int(a_y * (screen_height * 6 / 8) / room_height + screen_height / 8),
                ),
                (
                    (int(b_x * screen_width * 6 / 8 / room_width + screen_width / 8)),
                    int(b_y * (screen_height * 6 / 8) / room_height + screen_height / 8),
                ),
                5,
            )


def draw_people(surface: pygame.Surface, people: list[Person]) -> None:
    for person in people:
        if not person.is_outside:
            x, y = person.position
            pygame.draw.circle(
                surface,
                stress_color(person.stress),
                (
                    int(x * screen_width * 6 / 8 / room_width + screen_width / 8),
                    int(y * (screen_height * 6 / 8) / room_height + screen_height / 8),
                ),
                int(person.radius) * screen_width / room_width * 6 / 8,
            )


def game_loop() -> tuple[Simulation, list[list[int]]]:
    pygame.init()
    window = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Simulation")
    clock = pygame.time.Clock()
    simulation = Simulation(place_people())
    collision_grid = new_collision_grid()
    while simulation.anyone_remaining:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
        draw_room(window)
        draw_people(window, simulation.people)
        record_collisions(collision_grid, simulation.step())
        pygame.display.update()
        clock.tick(fps)
    pygame.quit()
    return simulation, collision_grid


# Console-script entry point: its return value goes to sys.exit, so it must return None
def main() -> None:
    game_loop()


if __name__ == "__main__":
    main()
