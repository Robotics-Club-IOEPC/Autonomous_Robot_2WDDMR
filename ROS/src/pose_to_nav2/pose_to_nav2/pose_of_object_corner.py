import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from nav2_msgs.msg import Path
from std_msgs.msg import Int8
from geometry_msgs.msg import PoseStamped

class PoseProvider(Node):
    
    def __init__(self):
        super().__init__('find_pose')
        
        self.get_logger().info('Looking for Object and corner.')
        
        self.sub_object = self.create_subscription(Marker,"/object_3d_marker",self.object_pose, 10)
        self.sub_corner = self.create_subscription(Marker,"/corner_3d_marker",self.corner_pose, 10)
        self.pub_pose_provider = self.create_publisher(Path,'/path',10)
        self.object_dict = {}
        self.corner_dict = {}
        self.task_completed = {}
        self.marker_received = False
        self.corner_availble = False
        
    def object_pose(self, data:Marker):
        if data.id in range(0, 4):  # Adjust the range as needed
            self.marker_received = True
            self.object_dict[data.id] = data.pose

            # Create a Path message
            path = Path()
            path.header.stamp = self.get_clock().now().to_msg()
            path.header.frame_id = 'map'  # Adjust as needed

            # Create a PoseStamped message for the object's pose
            pose_stamped = PoseStamped()
            pose_stamped.header.stamp = self.get_clock().now().to_msg()
            pose_stamped.header.frame_id = 'map'  # Adjust as needed
            pose_stamped.pose = data.pose

            # Add the PoseStamped message to the Path
            path.poses.append(pose_stamped)

            # Publish the Path
            self.pub_pose_provider.publish(path)
        
    def corner_pose(self, data:Marker):
        if data.id in range(4, 8):  # Adjust the range as needed
            self.corner_availble = True
            self.corner_dict[data.id] = data.pose

    def marker_available(self):
        return self.marker_received