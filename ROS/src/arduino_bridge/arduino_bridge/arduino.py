import rclpy
# import rospy
# import tf
import time
import serial
import numpy as np
from math import sin,cos,pi 
from rclpy.node import Node
from nav_msgs.msg import Odometry
# from geometry_msgs import Vector3Stamped
from geometry_msgs.msg import Twist , Quaternion
# from tf2_ros import TransformBroadcaster
from std_msgs.msg import Bool, Int8, Float32

# global arduino 
# arduino = serial.Serial('/dev/ttyACM0',9600)

# class Cmd_vel(Node):
#     def __init__(self):
#         super().__init__('cmd_vel')
#         self.get_logger().info('Looking for the Cmd_vel...')
#         self.cmd_vel = self.create_subscription(Twist,"/cmd_vel",self.callback_cmd_vel,10)
#         global arduino
        
#     def callback_cmd_vel(self, data : Twist):
#         demandx = data.linear.x
#         demandz = data.angular.z
#         self.send_command('X',demandx)
#         self.send_command('Z',demandz)
        
#     def send_command(self,command, value):
#         command_str = f"{command}{value}\n"  # Assuming commands are single characters (e.g., 'L', 'R')
#         arduino.write(command_str.encode())   
        

class OdometryPublisher(Node):
    def __init__(self):
        super().__init__('odometry_publisher')
        # self.wheel_speed  = self.create_subscription(Vector3Stamped,"/speed",self.publish_odometry, 10)
        self.publisher_ = self.create_publisher(Odometry, '/odom', 10)
        self.cmd_vel = self.create_subscription(Twist,"/cmd_vel",self.callback_cmd_vel,10)
        self.pub_gripper_state = self.create_publisher(Bool, '/gripper_state', 10)      #to read gripper state from arduino and publish
        self.sub_gripper_command = self.create_subscription(Int8,"/gripper_cmd",self.gripper_command,10)    #to send command for gripper to arduino
        self.pub_ir_scan = self.create_publisher(Float32, '/ir_scan', 10)
        self.pub_left_wheel_speed = self.create_publisher(Twist, '/left_wheel_speed', 10)
        self.pub_right_wheel_speed = self.create_publisher(Twist, '/right_wheel_speed', 10)
        timer_period = 0.030  # seconds
        self.timer = self.create_timer(timer_period, self.publish_odometry)
        self.wheel_sepration = 0.295
        self.theta = 0
        self.x = 0
        self.y = 0
        self.base_frame_id = 'base_link'
        self.odom_frame_id = 'odom'
        # global arduino
        self.arduino = serial.Serial('/dev/ttyACM0',9600)
        # self.odomBroadcaster = TransformBroadcaster(self)


    # def quaternion_from_euler(self,ai, aj, ak):
    #     ai /= 2.0
    #     aj /= 2.0
    #     ak /= 2.0
    #     ci = cos(ai)
    #     cj = cos(aj)
    #     si = sin(ai)
    #     sj = sin(aj)
    #     ck = cos(ak)
    #     sk = sin(ak)
    #     cc = ci*ck
    #     cs = ci*sk
    #     sc = si*ck
    #     ss = si*sk

    #     q = np.empty((4, ))
    #     q[0] = cj*sc - sj*cs
    #     q[1] = cj*ss + sj*cc
    #     q[2] = cj*cs - sj*sc
    #     q[3] = cj*cc + sj*ss

    #     return q

    def gripper_command(self,data:Int8):    #sending gripper command to arduino
        if(data.data == 1):
            self.send_command('G',1)
        if(data.data == 0):
            self.send_command('G',0)

    def callback_cmd_vel(self, data : Twist):
        demandx = data.linear.x
        demandz = data.angular.z
        self.send_command('X',round(demandx, 2))
        self.send_command('Z',round(demandz, 2))
        
        
    def send_command(self,command, value):
        bytes_written = 0
        command_str = f"{command}{value}\n"  # Assuming commands are single characters (e.g., 'L', 'R')
        
        if self.arduino.writable:
            self.arduino.reset_output_buffer()
            bytes_written = self.arduino.write(command_str.encode()) 
            # print("*")
        # time.sleep(0.1)
        print(f'command : {command}  value: {value}')
        if bytes_written == len(command_str.encode()):
            print("Command sent successfully")
        else:
            print("Error: Failed to send command")
    
        
    def publish_odometry(self):     #this function is for publishing the state comming from arduino which will run in every 0.010 seconds
        v_left = 0.0
        v_right = 0.0
        gripper_state = bool(1)
        ir_scan = float(0.0)
        try:
            line = self.arduino.readline()
            line = line.decode('utf-8')
            # print(line)
            # v_l,v_r = line.split(',')
            if line:
    # Split the line into v_left and v_right
                values = line.split(',')

                # Check if there are enough values
                if len(values) == 4:
                    v_left, v_right, gripper_state,ir_scan = values
                    # Check if the values are not empty before attempting conversion
                    if v_left and v_right and gripper_state and ir_scan:
                        try:
                            # print("values got")
                            v_left = float(v_left)
                            v_right = float(v_right)
                            gripper_state = bool(gripper_state)
                            ir_scan = float(ir_scan)
                            # Now v_left_float and v_right_float contain the float values
                            
                        except ValueError:
                            print("Error: Unable to convert values to float")
                    else:
                        print("Error: Empty values in the line")
                else:
                    print("Error: Invalid number of values in the line")
            else:
                print("Error: Empty line received")

            # file.writerow([distance,degree,time])
        except UnicodeDecodeError:
            print("Error decoding line.")
        # v_left = data.vector.x
        # v_right = data.vector.y
        # v_left = float(v_l)
        # v_right = float(v_r)
        gripper = Bool()
        try:
            gripper.data = gripper_state
        except TypeError:
            # Handle the exception if gripper_state is not of type bool
            print("Error: gripper_state is not of type bool")
        # gripper.data = gripper_state
        self.pub_gripper_state.publish(gripper)   #publishing state of gripper from arduino
        ir_distance = Float32()
        try:
            ir_distance.data = ir_scan
        except ValueError:
            # Handle the exception if ir_scan cannot be converted to float
            print("Error: ir_scan cannot be converted to float")
        # ir_distance.data = ir_scan
        self.pub_ir_scan.publish(ir_distance)
        v_rx = ( v_right + v_left ) /2
        # v_ry = 0 # we have a non-holonomic constraint (for a holonomic robot, this is non-zero)
        omega = ( v_right - v_left ) / self.wheel_sepration  # d denotes the distance between both wheels (track)
        # R = (self.wheel_sepration/2)*((v_left+v_right)/(v_right-v_left))
        left_wheel_speed = Twist()
        left_wheel_speed.linear.x = v_left
        left_wheel_speed.linear.y = 0.0
        self.pub_left_wheel_speed.publish(left_wheel_speed)
        right_wheel_speed = Twist()
        right_wheel_speed.linear.x = v_right
        right_wheel_speed.linear.y = 0.0
        self.pub_right_wheel_speed.publish(right_wheel_speed)
        print("#")
        
        # ICC = [self.x- R * sin(self.theta), self.y + R * cos(self.theta)]
        dt = 0.031
        delta_x = v_rx * cos(self.theta) * dt
        delta_y = v_rx * sin(self.theta) * dt
        delta_theta = omega * dt
        
        self.x = self.x + delta_x
        self.y = self.y + delta_y
        self.theta = self.theta + delta_theta
        
        
        # v_wx = v_rx * cos(self.theta) - v_ry * sin(self.theta)
        # v_wy = v_rx * sin(self.theta) + v_ry * cos(self.theta)
        # thetadot = omega_r
        
        quaternion = Quaternion()
        quaternion.x = 0.0
        quaternion.y = 0.0
        quaternion.z = sin( self.theta / 2 )
        quaternion.w = cos( self.theta / 2 )
        # self.odomBroadcaster.sendTransform(
        #     (self.x, self.y, 0),
        #     (quaternion.x, quaternion.y, quaternion.z, quaternion.w),
        #     self.get_clock().now().to_msg(),
        #     self.base_frame_id,
        #     self.odom_frame_id
        #     )
            
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = self.odom_frame_id
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0
        odom.pose.pose.orientation = quaternion
        odom.child_frame_id = self.base_frame_id
        odom.twist.twist.linear.x = v_rx
        odom.twist.twist.linear.y = 0.0
        odom.twist.twist.angular.z = omega
        self.publisher_.publish(odom)
        
        
        # t = TransformStamped()
        # # Read message content and assign it to
        # # corresponding tf variables
        # t.header.stamp = self.get_clock().now().to_msg()
        # t.header.frame_id = self.odom_frame_id
        # t.child_frame_id = self.base_frame_id

        # # Turtle only exists in 2D, thus we get x and y translation
        # # coordinates from the message and set the z coordinate to 0
        # t.transform.translation.x = self.x
        # t.transform.translation.y = self.y
        # t.transform.translation.z = 0.0

        # # For the same reason, turtle can only rotate around one axis
        # # and this why we set rotation in x and y to 0 and obtain
        # # rotation in z axis from the message
        # q = self.quaternion_from_euler(0, 0, self.theta)
        # t.transform.rotation.x = q[0]
        # t.transform.rotation.y = q[1]
        # t.transform.rotation.z = q[2]
        # t.transform.rotation.w = q[3]
        # self.odomBroadcaster.sendTransform(t)
    
        # msg = Odometry()
        # msg.header.stamp = self.get_clock().now().to_msg()
        # msg.header.frame_id = "odom"
        # msg.pose.pose.position.x = self.x
        # msg.pose.pose.position.y = self.y
        
        # msg.child_frame_id = "base_link"
        # msg.twist.twist = Twist(Vector3(v_rx, v_ry, 0), Vector3(0, 0, omega))
        # self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = OdometryPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()