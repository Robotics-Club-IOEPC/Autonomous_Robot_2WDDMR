import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import JointState

class JointStatePublisher(Node):
    def __init__(self):
        super().__init__('joint_state_publisher')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.cmd_vel = Twist()
        self.subscription = self.create_subscription(
            Twist,
            'wheel_speed',
            self.cmd_vel_callback,
            10)
        self.subscription  # prevent unused variable warning
        self.joint_state = JointState()

    def cmd_vel_callback(self, msg):
        self.cmd_vel = msg

    def update(self, event):
        #right wheel
        linear_x = self.cmd_vel.linear.x
        #left wheel
        linear_y = self.cmd_vel.linear.y

    def map_encoder_to_joint(self, encoder_value):
        #converting velocity m/s to radians -pi to pi
        joint_state = encoder_value * 3.14
        return joint_state

def main(args=None):
    rclpy.init(args=args)
    joint_state_publisher = JointStatePublisher()
    rclpy.spin(joint_state_publisher)
    joint_state_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()