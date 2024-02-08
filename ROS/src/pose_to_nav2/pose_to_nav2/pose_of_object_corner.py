import rclpy
from rclpy.node import Node
# from std_msgs.msg import Float64
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker
# from geometry_msgs.msg import Twist
from std_msgs.msg import Int8


class PoseProvider():
    
    def __init__(self):
        super().__init__('find_pose')
        
        self.get_logger().info('Looking for Object and corner.')
        
        self.sub_object = self.create_subscription(Marker,"/object_3d_marker",self.object_pose)
        self.sub_corner = self.create_subscription(Marker,"/corner_3d_marker",self.corner_pose)
        self.sub_pose_provider = self.create_subscription(Int8,'/pose_provider',self.pose_provider)
        self.object_dict = {}
        self.corner_dict = {}
        self.task_completed = {}
        
    def object_pose(self, data:Marker):
        if data.id == 0:
            if 'object_0' in self.task_completed:
                print("task completed")
            else:
                self.object_dict['object_0'] = data.pose.position
        if data.id == 1:
            if 'object_1' in self.task_completed:
                print("task completed")
            else:
                self.object_dict['object_1'] = data.pose.position
        if data.id == 2:
            if 'object_2' in self.task_completed:
                print("task completed")
            else:
                self.object_dict['object_2'] = data.pose.position
        if data.id == 3:
            if 'object_3' in self.task_completed:
                print("task completed")
            else:
                self.object_dict['object_3'] = data.pose.position
            
    def corner_pose(self, data:Marker):
        if data.id == 4:
            self.corner_dict['corner_0'] = data.pose.position
        if data.id == 5:
            self.corner_dict['corner_1'] = data.pose.position
        if data.id == 6:
            self.corner_dict['corner_2'] = data.pose.position
        if data.id == 7:
            self.corner_dict['corner_3'] = data.pose.position
            

    def pose_provider(self):
        if self.object_dict:
            first_key = next(iter(self.object_dict))
            print(self.object_dict[first_key])
            
        else:
            