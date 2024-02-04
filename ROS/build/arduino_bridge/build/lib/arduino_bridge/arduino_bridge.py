import rclpy
import math
import serial
from math import sin,cos,pi 
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs import Vector3Stamped
from geometry_msgs.msg import Twist, Vector3

# class Cmd_vel(Node):
#     def __init__(self):
#         super().__init__('cmd_vel')
#         self.get_logger().info('Looking for the Cmd_vel...')
#         self.image_sub = self.create_subscription(Twist,"/cmd_vel",self.callback_cmd_Vel,10)
        
#     def callback_cmd_vel(self,data : Twist):
        
        

class OdometryPublisher(Node):
    def __init__(self):
        super().__init__('odometry_publisher')
        # self.wheel_speed  = self.create_subscription(Vector3Stamped,"/speed",self.publish_odometry, 10)
        self.publisher_ = self.create_publisher(Odometry, 'odometry', 10)
        self.cmd_vel = self.create_subscription(Twist,"/cmd_vel",self.callback_cmd_Vel,10)
        timer_period = 0.010  # seconds
        self.timer = self.create_timer(timer_period, self.publish_odometry)
        self.wheel_sepration = 0.35
        self.theta = 0
        self.x = 0
        self.y = 0
        self.arduino = serial.Serial('/dev/ttyACM0',9600)

    
    def callback_cmd_vel(self, data : Twist):
        demandx = data.linear.x
        demandz = data.angular.z
        self.send_command('X',demandx)
        self.send_command('Z',demandz)
        
    def send_command(self,command, value):
        command_str = f"{command}{value}\n"  # Assuming commands are single characters (e.g., 'L', 'R')
        self.arduino.write(command_str.encode())
        
    def publish_odometry(self):
        try:
            line = self.arduino.readline()
            line = line.decode('utf-8')
            # print(line)
            v_left,v_right = line.split(',')
            # file.writerow([distance,degree,time])
        except UnicodeDecodeError:
            print("Error decoding line.")
        # v_left = data.vector.x
        # v_right = data.vector.y
        
        v_rx = ( v_right + v_left ) /2
        v_ry = 0 # we have a non-holonomic constraint (for a holonomic robot, this is non-zero)
        omega = ( v_right - v_left ) / self.wheel_seperation  # d denotes the distance between both wheels (track)
        R = (self.wheel_sepration/2)*((v_left+v_right)/(v_right-v_left))
        
        # ICC = [self.x- R * sin(self.theta), self.y + R * cos(self.theta)]
        dt = 0.1
        delta_x = v_rx * cos(self.theta) * dt
        delta_y = v_rx * sin(self.theta) * dt
        delta_theta = omega * dt
        
        self.x = self.x + delta_x
        self.y = self.y + delta_y
        self.theta = self.theta + delta_theta
        
        
        # v_wx = v_rx * cos(self.theta) - v_ry * sin(self.theta)
        # v_wy = v_rx * sin(self.theta) + v_ry * cos(self.theta)
        # thetadot = omega_r
        
        msg = Odometry()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "odom"
        msg.pose.pose.position.x = self.x
        msg.pose.pose.position.y = self.y
        
        # msg.child_frame_id = "base_link"
        # msg.twist.twist = Twist(Vector3(v_rx, v_ry, 0), Vector3(0, 0, omega))
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = OdometryPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()