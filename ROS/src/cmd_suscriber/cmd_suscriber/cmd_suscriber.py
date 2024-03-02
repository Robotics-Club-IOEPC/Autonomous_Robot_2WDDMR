import rclpy
from geometry_msgs.msg import Twist
import time

class CmdVelSubscriberNode:

    def __init__(self):
        self.node = rclpy.create_node('cmd_vel_subscriber')
        self.subscription = self.node.create_subscription(
            Twist,
            'cmd_vel',
            self.cmd_vel_callback,
            10)
        self.file_path = 'cmd_vel_values.txt'  # Path to the file where values will be stored
        self.file_handle = open(self.file_path, 'w')

    def cmd_vel_callback(self, msg):
        # Extract linear and angular velocities from the Twist message
        linear_velocity = msg.linear.x
        angular_velocity = msg.angular.z

        # Write the velocities to the file
        self.file_handle.write(f'Linear Velocity: {linear_velocity}, Angular Velocity: {angular_velocity}\n')

    def spin(self):
        rclpy.spin(self.node)

    def destroy_node(self):
        self.file_handle.close()
        self.node.destroy_node()

def main(args=None):
    rclpy.init(args=args)
    cmd_vel_subscriber = CmdVelSubscriberNode()
    try:
        cmd_vel_subscriber.spin()
    finally:
        cmd_vel_subscriber.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
