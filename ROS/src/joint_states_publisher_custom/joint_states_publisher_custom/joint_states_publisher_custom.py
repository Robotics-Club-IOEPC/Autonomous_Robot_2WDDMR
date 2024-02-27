import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist

class JointStatePublisher(Node):
    def __init__(self):
        super().__init__('joint_state_publisher')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.subscription_left = self.create_subscription(
            Twist,
            '/left_wheel_speed',
            self.left_wheel_callback,
            10)
        self.subscription_right = self.create_subscription(
            Twist,
            '/right_wheel_speed',
            self.right_wheel_callback,
            10)
        self.joint_state = JointState()
        self.joint_state.name = ["base_left_wheel_joint", "base_right_wheel_joint","base_back_left_wheel_joint","base_back_right_wheel_joint"]
        self.joint_state.position = [0.0, 0.0, 0.0, 0.0]  # Initialize position
        self.joint_state.velocity = [0.0, 0.0, 0.0, 0.0]  # Initialize velocity
        self.last_time = self.get_clock().now()

    def left_wheel_callback(self, msg):
        self.update_joint_state(0, msg.linear.x)  # or msg.angular.z

    def right_wheel_callback(self, msg):
        self.update_joint_state(1, msg.linear.x)  # or msg.angular.z

    def update_joint_state(self, index, wheel_speed):
        current_time = self.get_clock().now()
        # dt = (current_time - self.last_time).nanoseconds / 1e9  # Time elapsed since last message in seconds
        # self.last_time = current_time

        # Update joint states based on received wheel speed
        # velocity = self.map_encoder_to_joint(wheel_speed)
        self.joint_state.velocity[index] = wheel_speed
        self.joint_state.velocity[index+2] = wheel_speed #same speed as front wheel speed
        
        self.joint_state.position[index] += (wheel_speed/0.04) * 0.01  # Update position
        self.joint_state.position[index+2] += (wheel_speed/0.04) * 0.01  # same position as front wheel
        self.joint_state.header.stamp = current_time.to_msg()  # Add a timestamp

        print(f"Publishing joint_state: {self.joint_state}")  # Debugging print statement
        self.publisher_.publish(self.joint_state)

    # def map_encoder_to_joint(self, encoder_value):
    #     # Converting velocity m/s to radians -pi to pi
    #     joint_state = encoder_value * 3.14
    #     joint_state = (joint_state + 3.14) % (2 * 3.14) - 3.14
    #     return joint_state

def main(args=None):
    rclpy.init(args=args)
    joint_state_publisher = JointStatePublisher()
    rclpy.spin(joint_state_publisher)
    joint_state_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()