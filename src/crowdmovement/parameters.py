# Tunable scenario parameters
people_count = 100
mean_mass = 70  # kg
mean_diameter = 50  # cm

# Placement: consecutive failed draws before giving up
max_placement_failures = 300

# Simulation parameters (avoid changing unless tuning)
dt = 0.01  # time step (s)
mean_radius = mean_diameter / 2
radius_spread = mean_radius / 10
stress_growth = 0.1  # per second
stress_decay = 0.5  # per second

# Contact: linear spring-dashpot, both constants shared by every body and wall
contact_stiffness = 120_000  # kg/s², spring k
contact_damping = 2000  # kg/s, dashpot
desired_speed = 150  # cm/s
relaxation_time = 0.5  # s, time to close 63% of the gap to the desired speed
stress_per_force = stress_growth * relaxation_time / (mean_mass * desired_speed)
distance_outside = 4 * mean_radius  # cm past a door
