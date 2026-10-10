from crowdmovement.geometry import Polygon

# Tunable scenario parameters
people_count = 100
room_width = 1000
room_height = int(room_width / 1920 * 1080)
mean_mass = 70  # kg
mean_diameter = 50  # cm

# Placement: consecutive failed draws before restarting, and restarts before giving up
max_placement_failures = 50
max_placement_resets = 5

# Simulation parameters (avoid changing unless tuning)
dt = 0.01  # time step (s)
mean_radius = mean_diameter / 2
radius_spread = mean_radius / 10
max_speed = mean_diameter * 5
max_stress = 100
wall_damping = 0.5
wall_stress = 0.01
people_stress = 40  # per second of contact
stress_decay = 150  # per second
ray_offset = room_height / 30
contact_stiffness = 100  # per kg
contact_damping = 20  # per kg
dodge_obstacles_force = 1
obstacles: list[Polygon] = [
    [
        ((400, 140), (600, 140)),
        ((400, 140), (400, 280)),
        ((600, 140), (600, 280)),
        ((400, 280), (600, 280)),
    ]
]
# people are pushed to the left to avoid the obstacle
left_zones: list[Polygon] = [
    [
        ((400 - mean_diameter, 140 - 2 * mean_diameter), (400 - mean_diameter, 140)),
        ((500, 140 - 2 * mean_diameter), (500, 140)),
        ((400 - mean_diameter, 140 - 2 * mean_diameter), (500, 140 - 2 * mean_diameter)),
        ((400, 140), (500, 140)),
    ]
]
# people are pushed to the right
right_zones: list[Polygon] = [
    [
        ((500, 140 - 2 * mean_diameter), (500, 140)),
        ((600 + mean_diameter, 140 - 2 * mean_diameter), (600 + mean_diameter, 140)),
        ((500, 140 - 2 * mean_diameter), (600 + mean_diameter, 140 - 2 * mean_diameter)),
        ((500, 140), (600 + mean_diameter, 140)),
    ]
]


# Exits
exit_width = room_height // 2
exits = [(room_width / 2, room_height + exit_width)]
desired_speed = 130  # cm/s
max_acceleration = 200  # cm/s²
