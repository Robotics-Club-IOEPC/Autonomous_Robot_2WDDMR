import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Pose, Quaternion, Point, Vector3
from sensor_msgs.msg import JointState
from nav_msgs.msg import Odometry
from tf2_ros import TransformBroadcaster, StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped
import tf2_ros
import math

class JointStatePublisher(Node):
    def __init__(self):
        super().__init__('joint_state_publisher')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.odom_publisher = self.create_publisher(Odometry, 'odom', 10)
        self.subscription = self.create_subscription(
            Twist,
            '/wheel_speed',
            self.cmd_vel_callback,
            10)
        self.joint_state = JointState()
        self.joint_state.name = ["base_left_wheel_joint", "base_right_wheel_joint"]
        self.joint_state.position = [0.0, 0.0]  # Initialize position
        self.last_time = self.get_clock().now()
        self.x = 0.0
        self.y = 0.0
        self.th = 0.0
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)

    def cmd_vel_callback(self, msg):
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9  # Time elapsed since last message in seconds
        self.last_time = current_time

        # Update joint states based on received cmd_vel
        velocities = [self.map_encoder_to_joint(msg.linear.x), self.map_encoder_to_joint(msg.linear.y)]
        self.joint_state.velocity = velocities
        self.joint_state.position = [pos + vel * dt for pos, vel in zip(self.joint_state.position, velocities)]  # Update position
        self.joint_state.header.stamp = current_time.to_msg()  # Add a timestamp

        # Compute odometry
        delta_x = msg.linear.x * dt
        delta_y = msg.linear.y * dt
        delta_th = msg.angular.z * dt

        self.x += delta_x
        self.y += delta_y
        self.th += delta_th

        # Create odometry message
        odom = Odometry()
        odom.header.stamp = current_time.to_msg()
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_link"

        odom.pose.pose.position = Point(x=self.x, y=self.y, z=0.0)  # Use Point instead of Vector3
        q = tf2_ros.transformations.quaternion_from_euler(0, 0, self.th)
        odom.pose.pose.orientation = Quaternion(x=q[0], y=q[1], z=q[2], w=q[3])

        odom.twist.twist.linear = Vector3(x=msg.linear.x, y=msg.linear.y, z=0.0)
        odom.twist.twist.angular = Vector3(x=0.0, y=0.0, z=msg.angular.z)

        # Publish odometry message
        self.odom_publisher.publish(odom)

        # Publish transform
        t = TransformStamped()
        t.header.stamp = current_time.to_msg()
        t.header.frame_id = "odom"
        t.child_frame_id = "base_link"
        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0
        q = tf2_ros.transformations.quaternion_from_euler(0, 0, self.th)
        t.transform.rotation.x = q[0]
        t.transform.rotation.y = q[1]
        t.transform.rotation.z = q[2]
        t.transform.rotation.w = q[3]
        self.tf_broadcaster.sendTransform(t)

        print(f"Received cmd_vel: {msg}")  # Debugging print statement
        print(f"Publishing joint_state: {self.joint_state}")  # Debugging print statement
        self.publisher_.publish(self.joint_state)

    def map_encoder_to_joint(self, encoder_value):
        # Converting velocity m/s to radians -pi to pi
        joint_state = encoder_value * 3.14
        joint_state = (joint_state + 3.14) % (2 * 3.14) - 3.14
        return joint_state

def main(args=None):
    rclpy.init(args=args)
    joint_state_publisher = JointStatePublisher()
    rclpy.spin(joint_state_publisher)
    joint_state_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()