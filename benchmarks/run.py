"""Total time to fill and to evacuate the central-obstacle room: 100 people, 100 seeds.

A person-step is one person in the room for one step of the evacuation.
With --skip-evacuation, time the filling alone.
"""

import sys
from random import Random
from time import perf_counter

from crowdmovement.heatmap import Heatmap
from crowdmovement.presets import PRESETS
from crowdmovement.simulation import Simulation

evacuate = "--skip-evacuation" not in sys.argv
filling = evacuation = 0.0
person_steps = 0
for seed in range(100):
    start = perf_counter()
    layout = PRESETS["central-obstacle"]
    simulation = Simulation.start(layout, 100, Random(seed))
    filled = perf_counter()
    if evacuate:
        heatmap = Heatmap.empty(layout.width, layout.height)
        while not simulation.is_over:
            person_steps += len(simulation.people)
            simulation.step(heatmap.record)
    filling += filled - start
    evacuation += perf_counter() - filled

print(f"filling {filling:.2f} s, evacuation {evacuation:.2f} s, {person_steps} person-steps")
