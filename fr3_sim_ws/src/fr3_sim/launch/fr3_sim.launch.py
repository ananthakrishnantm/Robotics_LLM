# Copyright (c) 2024 Franka Robotics GmbH
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
import xacro

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, OpaqueFunction, ExecuteProcess, RegisterEventHandler
from launch.event_handlers import OnProcessExit

from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch import LaunchContext, LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

from launch.conditions import (
  IfCondition
)

from launch_ros.substitutions import FindPackageShare

def get_robot_description(context: LaunchContext, arm_id, load_gripper, franka_hand, gazebo_effort, rcm_controllers):
    arm_id_str = context.perform_substitution(arm_id)
    load_gripper_str = context.perform_substitution(load_gripper)
    franka_hand_str = context.perform_substitution(franka_hand)
    gazebo_effort_str = context.perform_substitution(gazebo_effort)

    controllers_yaml_str = "franka_gz_basic_controllers.yaml"

    rcm_controllers_str = rcm_controllers.perform(context)

    if rcm_controllers_str.lower() == "true":
        controllers_yaml_str = "franka_gz_rcm_controllers.yaml"

    elif gazebo_effort_str.lower() == "true":
        controllers_yaml_str = "franka_gz_effort_controllers.yaml"

    franka_xacro_file = os.path.join(
        get_package_share_directory('fr3_sim_description'),
        'robots',
        arm_id_str,
        arm_id_str + '.urdf.xacro'
    )

    robot_description_config = xacro.process_file(
        franka_xacro_file,
        mappings={
            'controllers_yaml': controllers_yaml_str,
            'arm_id': arm_id_str,
            'hand': load_gripper_str,
            'ros2_control': 'true',
            'gazebo': 'true',
            'gazebo_effort': gazebo_effort_str,
            'ee_id': franka_hand_str,
        }
    )
    robot_description = {'robot_description': robot_description_config.toxml()}

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[
            robot_description,
        ]
    )

    return [robot_state_publisher]


def controller_setup(context, initial_joint_controller, rcm_controllers):

    # Spawn controllers
    def controller_spawner(controllers, active=True):
        controller_spawner_timeout="10"
        inactive_flags = ["--inactive"] if not active else []
        return Node(
            package="controller_manager",
            executable="spawner",
            arguments=[
                "--controller-manager",
                "/controller_manager",
                "--controller-manager-timeout",
                controller_spawner_timeout,
            ]
            + inactive_flags
            + controllers,
        )

    controllers_active = [

    ]
    controllers_inactive = [
        "joint_impedance_example_controller",
        "joint_position_example_controller",
        "joint_velocity_example_controller",
        "fr3_arm_controller",
    ]

    rcm_controllers_str = rcm_controllers.perform(context)

    if rcm_controllers_str.lower() == "true":
        controllers_inactive.append("fr3_arm_compliant_controller")

    controllers_active.append(initial_joint_controller.perform(context))
    controllers_inactive.remove(initial_joint_controller.perform(context))


    controller_spawners = [
        controller_spawner(controllers_active),
        controller_spawner(controllers_inactive, active=False),
    ]

    return controller_spawners

def generate_launch_description():
    # Configure ROS nodes for launch
    load_gripper_name = 'load_gripper'
    franka_hand_name = 'franka_hand'
    arm_id_name = 'arm_id'
    namespace_name = 'namespace'
    gazebo_effort_name = 'gazebo_effort'
    launch_moveit_name = 'launch_moveit'
    launch_rviz_name = 'launch_rviz'
    rcm_controllers_name = 'rcm_controllers'
    initial_joint_controller_name = 'initial_joint_controller'

    load_gripper = LaunchConfiguration(load_gripper_name)
    franka_hand = LaunchConfiguration(franka_hand_name)
    arm_id = LaunchConfiguration(arm_id_name)
    namespace = LaunchConfiguration(namespace_name)
    gazebo_effort = LaunchConfiguration(gazebo_effort_name)
    launch_moveit = LaunchConfiguration(launch_moveit_name)
    launch_rviz = LaunchConfiguration(launch_rviz_name)
    rcm_controllers = LaunchConfiguration(rcm_controllers_name)
    initial_joint_controller = LaunchConfiguration(initial_joint_controller_name)

    load_gripper_launch_argument = DeclareLaunchArgument(
            load_gripper_name,
            default_value='true',
            description='true/false for activating the gripper')
    franka_hand_launch_argument = DeclareLaunchArgument(
            franka_hand_name,
            default_value='franka_hand',
            description='Default value: franka_hand')
    arm_id_launch_argument = DeclareLaunchArgument(
            arm_id_name,
            default_value='fr3',
            description='Available values: fr3, fp3 and fer')
    namespace_launch_argument = DeclareLaunchArgument(
        namespace_name,
        default_value='',
        description='Namespace for the robot. If not set, the robot will be launched in the root namespace.')
        
    initial_joint_controller_argument = DeclareLaunchArgument(
        initial_joint_controller_name,
        default_value="fr3_arm_controller",
        choices=[
            "joint_impedance_example_controller",
            "joint_position_example_controller",
            "joint_velocity_example_controller",
            "fr3_arm_controller",
            "fr3_arm_compliant_controller"
        ],
        description="Initially loaded robot controller. NOTE: fr3_arm_compliant_controller requires RCM.",
    )

    gazebo_effort_argument = DeclareLaunchArgument(
        gazebo_effort_name,
        default_value='false',
        description="Enables simulated effort interfaces for the controllers that require them",
    )

    launch_moveit_argument = DeclareLaunchArgument(
        launch_moveit_name,
        default_value='true',
        description="Directly launches the MoveIt config and RViz",
    )

    launch_rviz_argument = DeclareLaunchArgument(
        launch_rviz_name,
        default_value='false',
        description="Launches a basic RViz visualization in addition to Gazebo",
    )

    rcm_controllers_argument = DeclareLaunchArgument(
        rcm_controllers_name,
        default_value='false',
        description="Loads additional controllers for RCM support",
    )

    # Get robot description
    robot_state_publisher = OpaqueFunction(
        function=get_robot_description,
        args=[arm_id, load_gripper, franka_hand, gazebo_effort, rcm_controllers])

    controller_spawners = OpaqueFunction(
        function=controller_setup,
        args=[initial_joint_controller, rcm_controllers])

    # Gazebo Sim
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(get_package_share_directory('franka_description'))
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    gazebo_empty_world = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': [PathJoinSubstitution([FindPackageShare('fr3_sim'), 'worlds', 'empty_with_sensors.sdf']), ' -r']}.items(),
    )

    # Spawn
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        namespace=namespace,
        arguments=['-topic', '/robot_description'],
        output='screen',
    )

    load_joint_state_broadcaster = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
                'joint_state_broadcaster'],
        output='screen'
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/wrist_camera@sensor_msgs/msg/Image[gz.msgs.Image',
            '/wrist_camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ],
        output='screen'
    )

    # Visualize in RViz
    rviz_file = os.path.join(get_package_share_directory('franka_description'), 'rviz',
                             'visualize_franka.rviz')
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        namespace=namespace,
        arguments=['--display-config', rviz_file, '-f', 'world'],
        condition=IfCondition(launch_rviz)
    )

    moveit_setup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([PathJoinSubstitution([FindPackageShare('fr3_sim_moveit_config'), 'launch', 'moveit.launch.py'])]),
        condition=IfCondition(launch_moveit)
    )


    return LaunchDescription([
        rcm_controllers_argument,
        launch_moveit_argument,
        launch_rviz_argument,
        gazebo_effort_argument,
        load_gripper_launch_argument,
        franka_hand_launch_argument,
        arm_id_launch_argument,
        namespace_launch_argument,
        initial_joint_controller_argument,
        gazebo_empty_world,
        robot_state_publisher,
        rviz,
        spawn,
        bridge,
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=spawn,
                on_exit=[load_joint_state_broadcaster],
            )
        ),    
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=load_joint_state_broadcaster,
                on_exit=[controller_spawners],
            )
        ),
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=load_joint_state_broadcaster,
                on_exit=[moveit_setup],
            )
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            namespace=namespace,
            parameters=[
                {'source_list': ['joint_states'],
                 'rate': 30}],
        ),
    ])