# VEX Path Generator

A path planning and motion profiling tool developed for the VEX Robotics Competition. It allows users to draw autonomous routes on a field and generate coordinates and velocity profiles for a robot to follow.

## Example route

| Field editor | Generated motion profile |
| :---: | :---: |
| ![Six waypoints forming an S-shaped path across the VEX field](docs/field.png) | ![Linear velocity, angular velocity and curvature over time for the same route](docs/profile.png) |

Six waypoints define five spline segments. The planner exported 251 samples for this route. The plots show the planner's estimates using the default settings.

## How it works

The path is constructed using cubic Hermite splines. Each waypoint has an associated control point that determines the direction and magnitude of its tangent vector. Adjacent splines share tangent vectors to maintain a smooth transition between segments.

The program samples the path to calculate heading and estimate curvature. Forward and backward passes limit acceleration and braking. Angular velocity is calculated as speed times signed curvature. If the change in angular velocity is too large for a sample interval, the planner reduces speed and repeats the passes.

The program also plots linear velocity, angular velocity and curvature over time for analysis.

## Installation

Install the required dependencies and run the editor from the project directory.

~~~bash
python -m pip install numpy matplotlib pygame
python render.py
~~~

## Controls

| Input | Action |
|---|---|
| F | Add a waypoint at the cursor |
| Left-click and drag | Move a waypoint or control point |
| Right-click | Delete a waypoint |
| Close window | Generate the motion profile |

## Output

After the plot windows close, the program exports the path as a C++ vector with the following values for each sampled point.

~~~cpp
{x, y, heading, linear_velocity, angular_velocity}
~~~

The program overwrites ~../Robot/src/path_o.cpp~. The directory must exist before exporting.

The coordinate origin and axis orientation can be configured in [config.py](config.py). Motion constraints are defined in [hermite.py](hermite.py).
