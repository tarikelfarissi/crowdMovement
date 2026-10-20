# Tunable scenario parameters
mean_mass = 70  # kg
mean_diameter = 50  # cm

# Simulation parameters (avoid changing unless tuning)
mean_radius = mean_diameter / 2
radius_spread = mean_radius / 10
stress_growth = 0.1  # per second
stress_decay = 0.5  # per second
desired_speed = 150  # cm/s
relaxation_time = 0.5  # s, time to close 63% of the gap to the desired speed
stress_per_force = stress_growth * relaxation_time / (mean_mass * desired_speed)
