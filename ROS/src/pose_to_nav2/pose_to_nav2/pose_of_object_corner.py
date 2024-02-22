import rclpy
from rclpy.node import Node
# from std_msgs.msg import Float64
# from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Pose
from std_msgs.msg import Bool


class PoseProvider(Node):
    
    def __init__(self):
        super().__init__('find_pose')
        
        self.get_logger().info('Looking for Object and corner.')
        
        self.sub_object = self.create_subscription(Marker,"/object_3d_marker",self.object_pose,rclpy.qos.QoSPresetProfiles.SENSOR_DATA.value)
        self.sub_corner = self.create_subscription(Marker,"/corner_3d_marker",self.corner_pose,rclpy.qos.QoSPresetProfiles.SENSOR_DATA.value)
        # self.sub_pose_provider = self.create_subscription(Int8,'/pose_provider',self.pose_provider)
        timer_period = 1  # seconds
        self.timer = self.create_timer(timer_period, self.pose_provider)
        self.pub_marker_available = self.create_publisher(Bool,'/object_available',10)
        self.pub_corner_available = self.create_publisher(Bool,'/corner_available',10)
        self.pub_object_pose = self.create_publisher(Pose,'/object_pose',10)
        self.pub_corner_pose = self.create_publisher(Pose,'/corner_pose',10)
        self.object_dict = {}
        self.corner_dict = {}
        self.task_completed = {}
        # self.selected_object_key = ''
        
    def object_pose(self, data:Marker):     #this function is to store object position in dict if it is not completed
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
            
    def corner_pose(self, data:Marker):     #this function is to store corner position in dict
        if data.id == 4:
            self.corner_dict['corner_0'] = data.pose.position
        if data.id == 5:
            self.corner_dict['corner_1'] = data.pose.position
        if data.id == 6:
            self.corner_dict['corner_2'] = data.pose.position
        if data.id == 7:
            self.corner_dict['corner_3'] = data.pose.position
            

    def pose_provider(self):    #this function will be called in every 5 seconds
        if self.object_dict:
            pose_available = Bool()
            pose_available.data = True
            self.pub_marker_available.publish(pose_available)
            first_key = next(iter(self.object_dict))
            print(self.object_dict[first_key])
            pose_data = Pose()
            pose_data.position = self.object_dict[first_key]
            self.selected_object_key = first_key
            
        else:
            pose_available = Bool()
            pose_available.data = False
            self.pub_marker_available.publish(pose_available)
            
        try:
            if self.selected_object_key == 'object_0':
                self.selected_corner_key = 'corner_0'
            elif self.selected_object_key == 'object_1':
                self.selected_corner_key = 'corner_1'
            elif self.selected_object_key == 'object_2':
                self.selected_corner_key = 'corner_2'
            elif self.selected_object_key == 'object_3':
                self.selected_corner_key = 'corner_3'
            else:
                self.selected_corner_key = 'corner'
            if self.selected_corner_key in self.corner_dict:
                print("Selected object found in corner_dict.")
                pose_available = Bool()
                pose_available.data = True
                self.pub_corner_available.publish(pose_available)
                pose_data = Pose()
                pose_data.position = self.corner_dict[self.selected_corner_key]
                self.pub_corner_pose(pose_data)
                
            else:
                raise KeyError("Selected object not found in corner_dict.")
        except KeyError as e:
            self.get_logger().error(str(e))
            

def main(args=None):
    rclpy.init(args=args)
    node = PoseProvider()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()