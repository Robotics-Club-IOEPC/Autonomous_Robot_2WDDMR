import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import JointState

class JointStatePublisher(Node):
    def __init__(self):
        super().__init__('joint_state_publisher')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.subscription = self.create_subscription(
            Twist,
            '/wheel_speed',
            self.cmd_vel_callback,
            10)
        self.joint_state = JointState()
        self.joint_state.name = ["left_wheel_joint", "right_wheel_joint"]  # Add your joint names here

    def cmd_vel_callback(self, msg):
        # Update joint states based on received cmd_vel
        self.joint_state.velocity = [self.map_encoder_to_joint(msg.linear.x), self.map_encoder_to_joint(msg.linear.y)]
        self.joint_state.header.stamp = self.get_clock().now().to_msg()  # Add a timestamp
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