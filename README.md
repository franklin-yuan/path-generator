# VEX Path Generator

A path planning and motion profiling tool developed for the VEX Robotics Competition. It allows users to draw autonomous routes on a field and generate coordinates and velocity profiles for a robot to follow.

<img width="891" height="767" alt="A spline drawn on the VEX field" src="https://github.com/user-attachments/assets/63677d47-6724-4dab-bc00-14e42934b0a0" />

## How it works

The path is constructed using cubic Hermite splines. Each waypoint has an associated control point that determines the direction and magnitude of its tangent vector. Adjacent splines share tangent vectors to maintain a smooth transition between segments.

The program samples the path to calculate heading and estimate curvature. Forward and backward passes generate a velocity profile based on acceleration and velocity constraints.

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
