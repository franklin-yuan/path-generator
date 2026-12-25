# VEX Path Generator

A Python desktop tool for planning autonomous routes for the VEX Robotics Competition. Place waypoints on a field image, shape turns with draggable tangent handles, and inspect how linear and angular velocity change along the route. The planner exports sampled positions and motion data for a C++ robot project.

![VEX field editor with waypoints and tangent handles along a spline](https://github.com/user-attachments/assets/63677d47-6724-4dab-bc00-14e42934b0a0)

## Quick start

Use Python 3.9 or later with a graphical desktop. For a first run, start in an empty directory so the planner can write its output separately from any existing robot project.

> [!IMPORTANT]
> Export overwrites `../Robot/src/path_o.cpp`. Back up any existing file at that location before running the editor.

```sh
git clone https://github.com/franklin-yuan/path-generator.git
cd path-generator
python -m pip install numpy matplotlib pygame
python -c "from pathlib import Path; Path('../Robot/src').mkdir(parents=True, exist_ok=True)"
python render.py
```

Launch from the repository root so the editor can find the field image and resolve the output path. The sibling `Robot/src` directory can be empty for a local demo.

## Design a route

1. Hover over the starting position and press **F**. Move to the next position and press **F** again. The editor connects waypoints in placement order.
2. Add a third waypoint, then drag the smaller handle attached to the middle waypoint. The dashed line shows the tangent direction. Move the handle farther away to increase its influence on both sides of the turn.
3. **Left-drag** a waypoint to reposition it. Its handle stays in place, so check the curve after moving the waypoint. **Right-click** a waypoint to remove it and its handle.
4. With at least two distinct waypoints, close the editor to begin export. Review and close the path plot, then review and close the motion profile plots. Wait for the program to exit before opening the C++ file.

## From waypoints to motion

[render.py](render.py) converts mouse positions into field coordinates and builds a tangent vector from each waypoint to its handle. [hermite.py](hermite.py) fits a cubic Hermite spline between each pair of consecutive waypoints. Adjacent segments share a tangent at their common waypoint, which keeps the direction continuous through the turn.

The profiler samples the spline and uses its derivatives to estimate how sharply the path turns. A forward pass estimates the speed reachable over each sample interval. A backward pass adjusts earlier speeds to allow for braking. The planner then applies angular velocity corrections and plots linear velocity, angular velocity, and curvature against estimated elapsed time.

The editor requests zero starting and ending velocities. To tune the profile for a drivetrain, review `a_tan_max`, `a_rad_max`, `v_max`, and `omega_max` in `calcVelocities()` in [hermite.py](hermite.py).

## Coordinate system

The editor maps the active field to **360 × 360 units**, intended to represent centimeters. The lower-left corner is (0, 0), with positive x to the right and positive y upward. The green ring marks the configured fixed origin.

[config.py](config.py) controls how field positions map to robot coordinates.

| Setting | Default | Effect |
| --- | --- | --- |
| `useHardOrigin` | `True` | Subtract the fixed origin. Set to `False` to use the first sampled position instead. |
| `hardOrigin` | `[150, 30]` | Field position the robot treats as (0, 0) in fixed-origin mode. |
| `flipXY` | `True` | Swap the two position components after subtracting the origin. |

For example, the field position (180, 90) becomes (30, 60) after subtracting the default origin. With the axis swap enabled, the exported position is **(60, 30)**.

## C++ integration

The final file, `../Robot/src/path_o.cpp`, includes `main.h` and defines a `std::vector<std::vector<double>>` named `path`. Each row represents one sample in travel order.

| Index | Value | Meaning |
| --- | --- | --- |
| 0, 1 | x, y | Position after origin adjustment and optional axis swap |
| 2 | Heading | Degrees calculated from `atan2(Δx, Δy)` in the original field frame |
| 3 | v | Linear velocity |
| 4 | ω | Angular velocity |

The rows contain no timestamps. The robot-side controller handles timing and path tracking. The files in [paths/](paths/) are older examples with a different format. The current exporter temporarily writes raw samples to `path_o.cpp` before replacing them with the C++ vector.

### Validation before robot use

- Check headings against the final route. The preview accumulates headings across redraws, so exported angles can reflect an earlier edit. The axis swap applies only to position.
- Check the sampled endpoints against the intended start and finish. Sampling begins at spline parameter `t = 0.1` and can step past `t = 1`, so the exported endpoints can differ from the waypoints.
- Verify velocity units and limits against the drivetrain. The curvature calculation uses a nonstandard normalization, so treat the plotted curvature and derived speeds as experimental.
