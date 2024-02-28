import math

from geometry_msgs.msg import TransformStamped

import numpy as np

import rclpy
from rclpy.node import Node

from tf2_ros import TransformBroadcaster
from nav_msgs.msg import Odometry

# from turtlesim.msg import Pose


def quaternion_from_euler(ai, aj, ak):
    ai /= 2.0
    aj /= 2.0
    ak /= 2.0
    ci = math.cos(ai)
    si = math.sin(ai)
    cj = math.cos(aj)
    sj = math.sin(aj)
    ck = math.cos(ak)
    sk = math.sin(ak)
    cc = ci*ck
    cs = ci*sk
    sc = si*ck
    ss = si*sk

    q = np.empty((4, ))
    q[0] = cj*sc - sj*cs
    q[1] = cj*ss + sj*cc
    q[2] = cj*cs - sj*sc
    q[3] = cj*cc + sj*ss

    return q


class FramePublisher(Node):

    def __init__(self):
        super().__init__('turtle_tf2_frame_publisher')

        # Declare and acquire `turtlename` parameter
        # self.turtlename = self.declare_parameter(
        #   'turtlename', 'turtle').get_parameter_value().string_value

        # Initialize the transform broadcaster
        self.tf_broadcaster = TransformBroadcaster(self)
        self.tf_broadcaster_1 = TransformBroadcaster(self)
        self.tf_broadcaster_2 = TransformBroadcaster(self)

        # Subscribe to a turtle{1}{2}/pose topic and call handle_turtle_pose
        # callback function on each message
        self.subscription = self.create_subscription(
            Odometry,
            '/odom',
            self.odometry,
            1)
        self.subscription  # prevent unused variable warning

    def odometry(self, msg:Odometry):
        t = TransformStamped()

        # Read message content and assign it to
        # corresponding tf variables
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_footprint'

        # Turtle only exists in 2D, thus we get x and y translation
        # coordinates from the message and set the z coordinate to 0
        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = 0.0

        # For the same reason, turtle can only rotate around one axis
        # and this why we set rotation in x and y to 0 and obtain
        # rotation in z axis from the message
        
        t.transform.rotation.x = msg.pose.pose.orientation.x
        t.transform.rotation.y = msg.pose.pose.orientation.y
        t.transform.rotation.z = msg.pose.pose.orientation.z
        t.transform.rotation.w = msg.pose.pose.orientation.w

        # Send the transformation
        self.tf_broadcaster.sendTransform(t)
        # t_1 = TransformStamped()
        # t_1.header.stamp = self.get_clock().now().to_msg()
        # t_1.header.frame_id = 'base_link'
        # t_1.child_frame_id = 'laser'
        # t_1.transform.translation.x = msg.pose.pose.position.x
        # t_1.transform.translation.y = msg.pose.pose.position.y
        # t_1.transform.translation.z = 0.0
        # t_1.transform.rotation.x = msg.pose.pose.orientation.x
        # t_1.transform.rotation.y = msg.pose.pose.orientation.y
        # t_1.transform.rotation.z = msg.pose.pose.orientation.z
        # t_1.transform.rotation.w = msg.pose.pose.orientation.w
        # self.tf_broadcaster_1.sendTransform(t_1)
        
        # t_2 = TransformStamped()
        # t_2.header.stamp = self.get_clock().now().to_msg()
        # t_2.header.frame_id = 'base_link'
        # t_2.child_frame_id = 'base_footprint'
        # t_2.transform.translation.x = msg.pose.pose.position.x
        # t_2.transform.translation.y = msg.pose.pose.position.y
        # t_2.transform.translation.z = 0.0
        # t_2.transform.rotation.x = msg.pose.pose.orientation.x
        # t_2.transform.rotation.y = msg.pose.pose.orientation.y
        # t_2.transform.rotation.z = msg.pose.pose.orientation.z
        # t_2.transform.rotation.w = msg.pose.pose.orientation.w
        # self.tf_broadcaster_2.sendTransform(t_2)
        # t.header.frame_id = 'w'
        # t.child_frame_id = 'base_link'
        # self.tf_broadcaster.sendTransform(t)


def main():
    rclpy.init()
    node = FramePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    rclpy.shutdown()