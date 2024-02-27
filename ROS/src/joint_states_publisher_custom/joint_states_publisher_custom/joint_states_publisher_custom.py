import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import JointState
from nav_msgs.msg import Odometry

class JointStatePublisher(Node):
    def __init__(self):
        super().__init__('joint_state_publisher')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.subscription_twist = self.create_subscription(
            Twist,
            '/wheel_speed',
            self.cmd_vel_callback,
            10)
        self.subscription_odom = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10)
        
        self.joint_state = JointState()
        self.joint_state.name = ["odom_base_joint","base_left_wheel_joint", "base_right_wheel_joint"]
        self.joint_state.position = [0.0, 0.0, 0.0]  # Initialize positions
        self.last_time = self.get_clock().now()
        
    def odom_callback(self, msg):
        # Assuming Odometry message provides position information
        self.joint_state.position[0] = msg.pose.pose.position.x
        self.joint_state.position[1] = msg.pose.pose.position.y
        self.joint_state.position[2] = msg.pose.pose.position.z

    def cmd_vel_callback(self, msg):
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9  # Time elapsed since last message in seconds
        self.last_time = current_time

        # Update joint states based on received cmd_vel
        velocities = [self.map_encoder_to_joint(msg.linear.x), self.map_encoder_to_joint(msg.linear.y)]
        self.joint_state.velocity = velocities
        self.joint_state.position = [pos + vel * dt for pos, vel in zip(self.joint_state.position, velocities)]  # Update position
        self.joint_state.header.stamp = current_time.to_msg()  # Add a timestamp

        # print(f"Received cmd_vel: {msg}")  # Debugging print statement
        # print(f"Publishing joint_state: {self.joint_state}")  # Debugging print statement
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
