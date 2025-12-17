#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, PositionConstraint, OrientationConstraint, BoundingVolume
from geometry_msgs.msg import Pose, PoseStamped, Quaternion, Point, Vector3
from shape_msgs.msg import SolidPrimitive
from sensor_msgs.msg import JointState
from scipy.spatial.transform import Rotation

class FrankaMotionPlanner(Node):
    def __init__(self):
        super().__init__('franka_motion_planner')
        
        # Initialize action client
        self.move_group_client = ActionClient(self, MoveGroup, 'move_action')
        
        self.get_logger().info('Waiting for MoveGroup action server...')
        self.move_group_client.wait_for_server()
        self.get_logger().info('Connected to MoveGroup action server')
    
    def move_to_pose(self, x, y, z, roll=0.0, pitch=0.0, yaw=0.0):
        """Move end-effector to specified Cartesian pose"""
        goal = MoveGroup.Goal()
        goal.request.group_name = "fr3_arm"
        goal.request.num_planning_attempts = 10
        goal.request.allowed_planning_time = 5.0
        
        # Create target pose
        pose_stamped = PoseStamped()
        pose_stamped.header.frame_id = "fr3_link0"
        pose_stamped.pose.position = Point(x=x, y=y, z=z)
        
        # Convert Euler angles to quaternion
        r = Rotation.from_euler('xyz', [roll, pitch, yaw])
        quat = r.as_quat()
        pose_stamped.pose.orientation = Quaternion(x=quat[0], y=quat[1], 
                                                   z=quat[2], w=quat[3])
        
        # Create position constraint
        position_constraint = PositionConstraint()
        position_constraint.header.frame_id = "fr3_link0"
        position_constraint.link_name = "fr3_hand"
        position_constraint.target_point_offset = Vector3(x=0.0, y=0.0, z=0.0)  # Fixed: Use Vector3
        
        # Create constraint region (small sphere around target)
        sphere = SolidPrimitive()
        sphere.type = SolidPrimitive.SPHERE
        sphere.dimensions = [0.001]  # 1mm tolerance
        
        # Create bounding volume for the constraint region
        position_constraint.constraint_region = BoundingVolume()
        position_constraint.constraint_region.primitives.append(sphere)
        position_constraint.constraint_region.primitive_poses.append(pose_stamped.pose)
        position_constraint.weight = 1.0
        
        # Create orientation constraint
        orientation_constraint = OrientationConstraint()
        orientation_constraint.header.frame_id = "fr3_link0"
        orientation_constraint.link_name = "fr3_hand"
        orientation_constraint.orientation = pose_stamped.pose.orientation
        orientation_constraint.absolute_x_axis_tolerance = 0.1
        orientation_constraint.absolute_y_axis_tolerance = 0.1
        orientation_constraint.absolute_z_axis_tolerance = 0.1
        orientation_constraint.weight = 1.0
        
        # Add constraints to goal
        constraints = Constraints()
        constraints.position_constraints.append(position_constraint)
        constraints.orientation_constraints.append(orientation_constraint)
        goal.request.goal_constraints.append(constraints)
        
        # Send goal
        self.get_logger().info(f'Moving to position ({x:.3f}, {y:.3f}, {z:.3f})')
        future = self.move_group_client.send_goal_async(goal)
        
        return future

def main():
    rclpy.init()
    node = FrankaMotionPlanner()
    
    try:
        # Move to target pose
        future = node.move_to_pose(0.5, 0.0, 0.4)
        rclpy.spin_until_future_complete(node, future)
        
        goal_handle = future.result()
        if goal_handle.accepted:
            node.get_logger().info('Goal accepted, waiting for result...')
            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(node, result_future)
            
            result = result_future.result()
            if result.result.error_code.val == 1:  # SUCCESS
                node.get_logger().info('Motion completed successfully')
            else:
                node.get_logger().error(f'Motion failed with error code: {result.result.error_code.val}')
        else:
            node.get_logger().error('Goal rejected')
        
    except KeyboardInterrupt:
        node.get_logger().info('Interrupted by user')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()