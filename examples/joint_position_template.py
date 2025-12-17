#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint
from sensor_msgs.msg import JointState

class FrankaJointController(Node):
    def __init__(self):
        super().__init__('franka_joint_controller')
        
        # Initialize action client
        self.move_group_client = ActionClient(self, MoveGroup, 'move_action')
        
        self.get_logger().info('Waiting for MoveGroup action server...')
        self.move_group_client.wait_for_server()
        self.get_logger().info('Connected to MoveGroup action server')
        
        # Joint names for FR3
        self.joint_names = [
            "fr3_joint1", "fr3_joint2", "fr3_joint3", "fr3_joint4",
            "fr3_joint5", "fr3_joint6", "fr3_joint7"
        ]
    
    def move_to_joint_positions(self, joint_positions):
        """Move to specified joint positions
        
        Args:
            joint_positions: List of 7 joint angles in radians
        """
        if len(joint_positions) != 7:
            self.get_logger().error('Must provide exactly 7 joint positions')
            return None
        
        goal = MoveGroup.Goal()
        goal.request.group_name = "fr3_arm"
        goal.request.num_planning_attempts = 10
        goal.request.allowed_planning_time = 5.0
        
        # Create joint constraints
        constraints = Constraints()
        for name, position in zip(self.joint_names, joint_positions):
            joint_constraint = JointConstraint()
            joint_constraint.joint_name = name
            joint_constraint.position = position
            joint_constraint.tolerance_above = 0.001
            joint_constraint.tolerance_below = 0.001
            joint_constraint.weight = 1.0
            constraints.joint_constraints.append(joint_constraint)
        
        goal.request.goal_constraints.append(constraints)
        
        # Send goal
        self.get_logger().info(f'Moving to joint positions: {joint_positions}')
        future = self.move_group_client.send_goal_async(goal)
        
        return future

def main():
    rclpy.init()
    node = FrankaJointController()
    
    try:
        # Home position (all zeros)
        home_position = [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785]
        
        future = node.move_to_joint_positions(home_position)
        rclpy.spin_until_future_complete(node, future)
        
        goal_handle = future.result()
        if goal_handle.accepted:
            node.get_logger().info('Goal accepted, waiting for result...')
            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(node, result_future)
            
            result = result_future.result()
            if result.result.error_code.val == 1:
                node.get_logger().info('Reached target joint positions')
            else:
                node.get_logger().error(f'Failed with error: {result.result.error_code.val}')
        
    except KeyboardInterrupt:
        node.get_logger().info('Interrupted')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()