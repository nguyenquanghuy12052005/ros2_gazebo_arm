#!/usr/bin/env python3
import sys
import termios
import tty
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from control_msgs.action import FollowJointTrajectory, GripperCommand
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration


def get_key():
    """Read one key from keyboard"""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return key


class ArmKeyboardController(Node):

    def __init__(self):
        super().__init__('arm_keyboard_controller')

        # Action clients
        self.arm_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )

        self.gripper_client = ActionClient(
            self,
            GripperCommand,
            '/gripper_action_controller/gripper_cmd'
        )

        self.get_logger().info('Waiting for controllers...')
        self.arm_client.wait_for_server()
        self.gripper_client.wait_for_server()
        self.get_logger().info('Controllers ready!')

        # Joint names (PHẢI đúng URDF)
        self.joint_names = [
            'link1_to_link2',
            'link2_to_link3',
            'link3_to_link4',
            'link4_to_link5',
            'link5_to_link6',
            'link6_to_link6_flange'
        ]

        # Current joint states
        self.joint_positions = [0.0] * 6

        self.step = 0.05  # radian per key press

        self.print_help()

    def print_help(self):
        print("""
================ ARM KEYBOARD CONTROL =================

Joint control:
  1 / q : Joint1 + / -
  2 / w : Joint2 + / -
  3 / e : Joint3 + / -
  4 / r : Joint4 + / -
  5 / t : Joint5 + / -
  6 / y : Joint6 + / -

Gripper:
  o : Open gripper
  c : Close gripper

Other:
  x : Exit

========================================================
""")

    def send_arm(self):
        point = JointTrajectoryPoint()
        point.positions = self.joint_positions
        point.time_from_start = Duration(sec=1)

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joint_names
        goal.trajectory.points = [point]

        self.arm_client.send_goal_async(goal)

    def send_gripper(self, pos):
        goal = GripperCommand.Goal()
        goal.command.position = pos
        goal.command.max_effort = 5.0
        self.gripper_client.send_goal_async(goal)

    def run(self):
        while rclpy.ok():
            key = get_key()

            if key == 'x':
                break

            # Joint controls
            if key == '1':
                self.joint_positions[0] += self.step
            elif key == 'q':
                self.joint_positions[0] -= self.step

            elif key == '2':
                self.joint_positions[1] += self.step
            elif key == 'w':
                self.joint_positions[1] -= self.step

            elif key == '3':
                self.joint_positions[2] += self.step
            elif key == 'e':
                self.joint_positions[2] -= self.step

            elif key == '4':
                self.joint_positions[3] += self.step
            elif key == 'r':
                self.joint_positions[3] -= self.step

            elif key == '5':
                self.joint_positions[4] += self.step
            elif key == 't':
                self.joint_positions[4] -= self.step

            elif key == '6':
                self.joint_positions[5] += self.step
            elif key == 'y':
                self.joint_positions[5] -= self.step

            # Gripper
            elif key == 'o':
                self.get_logger().info('Open gripper')
                self.send_gripper(0.0)
                continue

            elif key == 'c':
                self.get_logger().info('Close gripper')
                self.send_gripper(-0.7)
                continue

            self.send_arm()
            self.get_logger().info(f'Joints: {self.joint_positions}')


def main():
    rclpy.init()
    node = ArmKeyboardController()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

