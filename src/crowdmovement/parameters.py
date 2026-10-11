# Tunable scenario parameters
people_count = 100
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
max_stress = 255
people_stress = 30  # per second, for a person pressed with the full drive force
stress_decay = 150  # per second
contact_stiffness = 100  # per kg
contact_damping = 20  # per kg
wall_stiffness = 400  # per kg
wall_damping = 40  # per kg
dodge_obstacles_force = 1
desired_speed = 130  # cm/s
max_acceleration = 200  # cm/s²
stress_per_force = people_stress / (mean_mass * max_acceleration)
distance_outside = 4 * mean_radius  # cm past a door
