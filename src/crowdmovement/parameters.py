from math import sqrt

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
people_stress = 30 / 255  # per second at full drive force; stress saturates at 1
stress_decay = 150 / 255  # per second
contact_stiffness = 1000  # s⁻²
contact_damping = 2 * sqrt(contact_stiffness)  # optimal damping (s⁻¹)
desired_speed = 200  # cm/s
max_acceleration = 300  # cm/s²
stress_per_force = people_stress / (mean_mass * max_acceleration)
distance_outside = 4 * mean_radius  # cm past a door
