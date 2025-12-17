# Franka FR3 simulation with Ignition Gazebo

**This version is now fully compatible with RCM, hopefully nothing has exploded.**

This repo includes packages for a basic Ign Gazebo simulation setup based on *franka_ros2*, and an accompanying MoveIt config. With the included launch files, you can control the simulated Franka FR3 robot using MoveIt. They also set up sim time with *ros_gz_bridge*. **The number of launch files has grown quite a bit, some of these might get replaced by command line arguments at some point.**

## NOTICE!

There are some intermittent issues with the effort-based Joint Trajectory controller not being able to maintain end effector orientation, leading to failure messages in MoveIt. This appears to be just be some weird quirk of the simulation plugins provided by Franka with no easy fix. For now, the default  approach is to use position-velocity interfaces instead, while the effort controller is delegated to a separate launch file.

https://control.ros.org/rolling/doc/ros2_controllers/joint_trajectory_controller/doc/userdoc.html

## Contributing

If you think you could add something useful or fix a bug, great! I suggest the following procedure for contributing to this repo:

### 1. Clone the repo
```
git clone https://gitlab.tuni.fi/ATME/cognitive-robotics/fr3_sim.git
```
### 2. Create a new branch and switch to it to make changes
```
git branch <name>
git checkout <name>
```
### 3. Develop your changes, while periodically pushing the new branch
```
git push origin <name>
```
### 4. Let me know you have something ready, and I'll handle merging it. I'll also delete the branch after, unless you'd like to keep it for some reason.

## Requirements

Overlaying workspaces is recommended for better maintainability, in the order moveit2_ws->franka_ros2_ws->fr3_sim_ws. Or, if working with e.g. RCM code, moveit2_ws->franka_ros2_ws->rcm_dev_ws->fr3_sim_ws. Sourcing the simulator last makes it possible to add new controllers etc. from development workspaces.

You can try to use binary packages instead of building MoveIt 2 and Franka ROS2 from source, but this is untested. Additional notes on the steps are listed below.

### 1. MoveIt2 (and MoveIt Tutorials)
Binary installation is the quickest and easiest method, and should be sufficient for most purposes.

https://moveit.ai/install-moveit2/binary/

### 2. Franka ROS2

This version is tested with the v2.0.2, just checkout the right tag and follow the [official setup instructions].

[official setup instructions]: https://github.com/frankarobotics/franka_ros2/tree/v2.0.2

**Short version**

Create a workspace and clone to *src*:

    git clone https://github.com/frankarobotics/franka_ros2.git src

Checkout the tag

    cd src && git checkout v2.0.2 && cd ..

Back to the workspace and clone dependencies

    vcs import src < src/franka.repos --recursive --skip-existing

Run rosdep

    rosdep install --from-paths src --ignore-src --rosdistro humble -y

and build

    colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release

### 3. FR3 Sim

Source your franka_ros2_ws, make a new workspace and clone this repo to *src* or subdirectory. 

    git clone https://gitlab.tuni.fi/ATME/cognitive-robotics/fr3_sim.git src

Checkout the branch (if using something other than master)

    cd src && git checkout <branch> && cd ..

Build with

    colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-build

or whatever is appropriate for your use case.

## Operation

### RCM Specific

Launch fr3_sim with support for the RCM cartesian impedance controller, and optionally activate it by default with `initial_joint_controller:=fr3_arm_compliant_controller`.

    ros2 launch fr3_sim fr3_sim.launch.py gazebo_effort:=true rcm_controllers:=true

### General

There is also a MoveIt compatible Joint Trajectory controller, using either the position/velocity or effort interfaces of the FR3.

Position/velocity (most reliable):

    ros2 launch fr3_sim fr3_sim.launch.py

Effort (not as stable in simulation, but necessary for some controllers):

    ros2 launch fr3_sim fr3_sim.launch.py gazebo_effort:=true

To see all options:

    ros2 launch fr3_sim fr3_sim.launch.py -s

If disabled in the options of *fr3_sim.launch.py*, MoveIt can also be launched separately.

    ros2 launch fr3_sim_moveit_config moveit.launch.py

This launches the RViz GUI, but you can of course also start using the various APIs like Move Group:

https://moveit.picknik.ai/main/doc/examples/move_group_interface/move_group_interface_tutorial.html

Optionally, you can now easily test controller switching.

List controllers:

    ros2 control list_controllers

Switch to Joint Velocity Example Controller:

    ros2 control switch_controllers --deactivate fr3_arm_controller --activate joint_velocity_example_controller

## Troubleshooting

Things that might helps solve some common issues.

If Gazebo is having trouble finding the model:

    export GZ_SIM_RESOURCE_PATH=${GZ_SIM_RESOURCE_PATH}:/path/to/franka_ros2_ws/src

OpenGL errors:

    export LIBGL_ALWAYS_SOFTWARE=1

Or, on WSL 2 you can try updating Mesa from a more up to date repository. For example, this may get rid of a black screen in RViz:

    sudo add-apt-repository ppa:kisak/kisak-mesa
    sudo apt update
    sudo apt upgrade -y
    # if you haven't done already
    sudo apt install mesa-vdpau-drivers
