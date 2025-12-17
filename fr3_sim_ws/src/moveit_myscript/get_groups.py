#!/usr/bin/env python3
import rclpy
from moveit_commander import RobotCommander

try:
    rclpy.init()
    robot = RobotCommander()
    print("Available groups:", robot.get_group_names())
finally:
    rclpy.shutdown()