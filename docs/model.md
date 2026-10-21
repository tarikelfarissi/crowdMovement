# Model

Each person is a disc moved by two forces.
Units are SI: m, kg and s.

## Forces

| Force | Type | Formula | Values |
|---|---|---|---|
| Walking | Relaxation [1] | $m\,(v_0\mathbf e - \mathbf v)/\tau$ | $v_0 = 1.5 \pm 0.3$ m/s, $\tau = 0.5$ s |
| Contact | Linear spring–dashpot [2] | $k\,\delta + c\,\dot\delta$ | $k = 1.2\times10^5$ kg/s² [1], $c = 1470$ kg/s |
| Wall | Linear spring–dashpot [2] | $2k\,\delta + 2c\,\dot\delta$ | |

- $m$: mass of the person
- $v_0$: desired speed
- $\mathbf e$: direction to the exit
- $\mathbf v$: current velocity
- $\tau$: relaxation time to reach the desired speed
- $k$: stiffness of two people pressed together
- $c$: damping of two people pressed together, which absorbs part of the bounce
- $\delta$: overlap between two bodies, or a body and a wall
- $\dot\delta$: speed at which they come together

## Choices

- Radius 0.25 m ± 10 %, mass grows with size (57–85 kg). [4] also varies the mass.
- $c$ gives a bounce of 0.3 between two average people. [4] measured 0.1 to 0.5.
- Two people squeeze in series, so a wall, where only the person deforms, pushes with $2k$ and $2c$.
  Walls then bounce at 0.3 too. [1] and [3] use the same constants for both.
- 1.5 m/s is a hurried walk, the top of the range in [1].
  Each person draws their own desired speed uniformly within ± 0.3 m/s, the spread [3] gives adults.
- No force before contact, so the model suits dense crowds [4].
- Stress and heatmap are our own. Stress is only displayed.

## Limits

- Crowds jam at narrow doors. People form an arch across the door, pressed against both sides.
- Everyone walks to the same door, and nothing else pushes them.
  So the arch holds and the flow can stop for good.
- In [1], arches break again and people get out in bursts. Not here.
- Missing: friction between people and on walls [1], [2], and impatience that makes people push harder over time [1].
  These change how arches form and break.

## References

1. Helbing, Farkas, Vicsek (2000). Simulating dynamical features of escape panic.
2. Cundall, Strack (1979). A discrete numerical model for granular assemblies.
3. Korhonen, Hostikka. FDS+Evac Technical Reference and User's Guide.
4. Alonso-Marroquín et al. (2013). Simulation of counter flow pedestrian dynamics in hallways using spheropolygons.
