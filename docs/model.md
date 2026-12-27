# Model

Each person is a disc moved by two kinds of force: walking and contact.
Units are SI: m, kg and s.

## Forces

| Force | Type | Formula | Values |
|---|---|---|---|
| Walking | Relaxation [1] | $m\,(v_0\mathbf e - \mathbf v)/\tau$ | $v_0 = 1.5 \pm 0.3$ m/s, $\tau = 0.5$ s |
| Contact | Linear spring–dashpot [2] | $\max(0,\ k\,\delta + c\,\dot\delta)$ | $k = 1.2\times10^5$ kg/s² [1], $c = 1470$ kg/s |
| Wall | Linear spring–dashpot [2] | $\max(0,\ 2k\,\delta + 2c\,\dot\delta)$ | |

- $m$: mass of the person
- $v_0$: desired speed
- $\mathbf e$: walking direction, see Steering
- $\mathbf v$: current velocity
- $\tau$: relaxation time to reach the desired speed
- $k$: stiffness of two people pressed together
- $c$: damping of two people pressed together, which absorbs part of the bounce
- $\delta$: overlap between two bodies, or a body and a wall
- $\dot\delta$: speed at which they come together

## Steering

- Each person walks to the nearest point of their nearest door, kept one radius away from its posts.
- Walls and obstacles are ignored until touched.
  A person touching a wall that is in their way walks along it, toward the end nearer their target.

## Start of a run

- The doors stay closed while the room fills.
- Everyone is placed in the room at the same time, so many people overlap.
- They push each other apart for 1 s, moving at 1.8 m/s at most.
  Without this limit, the strongest pushes would send people through the walls.
- By default, a room gets 4 people per m² of free floor.
  This is everyone side by side in rows, for bodies of radius 0.25 m.
- `--crowd-size` can go up to 7 people per m².
  People are then pressed together, which is very dangerous in real crowds.

## End of a run

- A run is over once everyone has left. The time reported is the last exit.
- It is stalled once nobody has left for 10 s, counted from the last exit,
  or from the time the slowest walker needs to follow two walls to a door if that is later.

## Choices

- The crowd is fluid-like on purpose: there is no friction, so bodies slide freely past each other and along walls.
  The damping $c$ only acts along the line between two bodies, on the bounce.
- Contact forces push and never pull. Without the $\max$, the damping would hold
  two bodies together as they move apart, and stress and heat would count that pull as pressure.
- Times are not calibrated on real crowds.
  A door of 2 m or more lets about 4 people per metre through each second, more than real crowds manage.
- Radius 0.25 m ± 10 %, mass grows with size (57–85 kg). [4] also varies the mass.
- $c$ gives a bounce of 0.4 between two average people. [4] measured 0.1 to 0.5.
- Two people squeeze in series, so a wall, where only the person deforms, pushes with $2k$ and $2c$.
  Walls then bounce at 0.4 too. [1] and [3] use the same constants for both.
- 1.5 m/s is a hurried walk, the top of the range in [1].
  Each person draws their own desired speed uniformly within ± 0.3 m/s, the spread [3] gives adults.
- No force before contact, so the model suits dense crowds [4].
- Stress and heatmap are our own. Stress is only displayed.
  The heatmap sums the contact forces over time, in N·s per cell of 0.25 m, slightly blurred,
  and is coloured relative to the hottest cell of the run.

## Limits

- Crowds jam at narrow doors. People form an arch across the door, pressed against both sides.
- Everyone keeps walking to their nearest door, and nothing else pushes them.
  So the arch holds and the flow can stop for good.
- In [1], arches break again and people get out in bursts. Not here.
- Friction between people and on walls [1], [2], left out by choice,
  and impatience that makes people push harder over time [1] would change how arches form and break.

## References

1. Helbing, Farkas, Vicsek (2000). Simulating dynamical features of escape panic.
2. Cundall, Strack (1979). A discrete numerical model for granular assemblies.
3. Korhonen, Hostikka. FDS+Evac Technical Reference and User's Guide.
4. Alonso-Marroquín et al. (2013). Simulation of counter flow pedestrian dynamics in hallways using spheropolygons.
