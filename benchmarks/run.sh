#!/bin/sh
# Time and CPU instructions of benchmarks/run.py. Linux only, run from the project root.
# If perf is refused: sudo sysctl kernel.perf_event_paranoid=2

uv run taskset -c 0 perf stat -e instructions:u python benchmarks/run.py

# Filling alone. Instructions of the evacuation: the count above minus this one.
uv run taskset -c 0 perf stat -e instructions:u python benchmarks/run.py --skip-evacuation
