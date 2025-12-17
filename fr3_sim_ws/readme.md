To make gazebo work,

first install franka from the repo they provided

make sure the fr3_sim_ws workspace is craeted and then create an src folder inside it

the build it using:
colcon build

source it
source install/setup.bash

source /opt/ros/humble/setup.bash
source ~/franka_ros_ws/install/setup.bash
source ~/fr3_sim_ws/install/setup.bash

command used to run it
ros2 launch fr3_sim fr3_sim.launch.py

// camera
the reason why the normal camera plugin didnt work was because, the sdf environment created for the gazebo, didnt have plugin. so for simulation the environment also needs plugin activated.

so created another world in :
./worlds/empty_with_sensors.sdf

then install it in CMakeLists.txt, the "worlds" folder was added here

# Install files

install(
DIRECTORY
launch config worlds
DESTINATION share/${PROJECT_NAME}
)

added the world sdf file line to :
./fr3_sim.launch.py

```
launch_arguments={'gz_args': [PathJoinSubstitution([FindPackageShare('fr3_sim'), 'worlds', 'empty_with_sensors.sdf']), ' -r']}.items()
```
