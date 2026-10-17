from math import log, pi, sqrt

# Tunable scenario parameters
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

# Contact: linear spring-dashpot
contact_stiffness = 120_000  # kg/s², spring force per cm of overlap
contact_restitution = 0.3  # bodies separate at 30% of the speed they collided at
contact_damping = (
    -2
    * log(contact_restitution)
    * sqrt(contact_stiffness * mean_mass / 2)
    / sqrt(pi**2 + log(contact_restitution) ** 2)
)  # kg/s, dashpot force per cm/s of approach speed
# Two people squeeze in series; against a wall the person alone deforms
wall_stiffness = 2 * contact_stiffness  # kg/s²
wall_damping = 2 * contact_damping  # kg/s
desired_speed = 150  # cm/s
relaxation_time = 0.5  # s, time to close 63% of the gap to the desired speed
stress_per_force = stress_growth * relaxation_time / (mean_mass * desired_speed)
distance_outside = 4 * mean_radius  # cm past a door
stall_time = 10  # s : before a run counts as blocked
