#! /usr/bin/python3
import rclpy
from rclpy.node import Node
# from std_msgs.msg import Float64
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_msgs.msg import Int8

class FollowWall(Node):
    
    def __init__(self):
        super().__init__('follow_wall')
        
        self.get_logger().info('Looking for Corner.')
        self.corner_sub = self.create_subscription(Int8,"/follow_wall",self.follow_wall)
        self.cmd_pub = self.create_publisher(Twist,"/cmd_vel",10)
        self.regions_ = {
            "front": 0,
            "fright": 0,
            "right": 0,
            "left": 0,
            "fleft": 0
        }
        self.state_ = 0

        self.state_dct_ = {
            0: "find wall",
            1: "turn left",
            2: "turn right"
        }

    def change_state(self,state):
        if state is not self.state_:
            print("State change from [{}] to [{}]".format(self.state_dct_[self.state_], self.state_dct_[state]))
            self.state_ = state
    
    def turn_right():
        msg = Twist()
        msg.angular.z = 0.3
        return msg

    def turn_left():
        msg = Twist()
        msg.angular.z = -0.3
        return msg

    def follow_the_wall():
        msg = Twist()
        msg.linear.x = 0.5
        return msg

        
    def take_action(self):
        regions = self.regions_

        self.state_discription = ""

        d = 1.5
        
        if regions["front"] > d and regions["fleft"] > d and regions["fright"] > d:
            state_discription = "case-1 none"
            self.change_state(0)
        
        elif regions["front"] < d and regions["fleft"] > d and regions["fright"] > d:
            state_discription = "case-2 front"
            self.change_state(1)

        elif regions["front"] > d and regions["fleft"] > d and regions["fright"] < d:
            state_discription = "case-3 front_right"
            self.change_state(2)

        elif regions["front"] > d and regions["fleft"] < d and regions["fright"] > d:
            state_discription = "case-4 front_left"
            self.change_state(0)

        elif regions["front"] < d and regions["fleft"] > d and regions["fright"] < d:
            state_discription = "case-5 front and fright"
            self.change_state(1)

        elif regions["front"] < d and regions["fleft"] < d and regions["fright"] > d:
            state_discription = "case-6 front and fleft"
            self.change_state(1)

        elif regions["front"] < d and regions["fleft"] < d and regions["fright"] < d:
            state_discription = "case-7 front and fright and fleft"
            self.change_state(1)

        elif regions["front"] > d and regions["fleft"] < d and regions["fright"] < d:
            state_discription = "case-8 fright and fleft"
            self.change_state(0)

        else:
            state_discription = "unknown case!"
            self.get_logger().info(self.regions)
        
        
        
    def clbk_laser(self,msg):
        self.regions_ = {
            "front": min(min(msg.ranges[0:143]), 10),
            "fright": min(min(msg.ranges[144:286]), 10),
            "right": min(min(msg.ranges[287:430]), 10),
            "left": min(min(msg.ranges[431:574]), 10),
            "fleft": min(min(msg.ranges[575:719]), 10)
        }
    
        self.take_action()
        
    

    def follow_wall(self,data:Int8):
        if(data.data == 1):
            self.laser_sub = self.create_subscription(LaserScan, "/scan", self.clbk_laser)
            msg = Twist()
            if self.state_ == 0:
                msg = self.follow_the_wall()
            elif self.state_ == 1:
                msg = self.turn_left()
            elif self.state_ == 2:
                msg = self.turn_right()
                pass
            else:
                self.get_logger().info('Unknown state!')
            
            self.cmd_pub.publish(msg)
        else:
            self.get_logger().info(f'No need to follow wall. Input : {data.data}')



def main(args=None):
    rclpy.init(args=args)
    follow_wall = FollowWall()
    rclpy.spin(follow_wall)
    follow_wall.destroy_node()
    rclpy.shutdown()