import rclpy
import math
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float64

class LidarDirectionReader(Node):
    def __init__(self):
        super().__init__('lidar_direction_reader')
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',  # Replace 'lidar_topic' with the actual LiDAR topic
            self.lidar_callback,
            10)
        self.front_distance_pub = self.create_publisher(Float64, '/front_distance', 10)
        self.left_distance_pub = self.create_publisher(Float64, '/left_distance', 10)
        self.right_distance_pub = self.create_publisher(Float64, '/right_distance', 10)
        self.angle_increment = None
        self.range_min = None
        self.range_max = None
        # self.distance_sent = Distance()

    def lidar_callback(self, msg):
        # Save angle increment and range limits (if not already saved)
        if self.angle_increment is None:
            self.angle_increment = msg.angle_increment
            self.range_min = msg.range_min
            self.range_max = msg.range_max

        # Calculate index of the desired direction (e.g., 0 degrees)
        desired_direction_index_front = 0  # Replace with desired angle in radians
        index_front = int(desired_direction_index_front / self.angle_increment)
        desired_direction_index_left = 1.57  # Replace with desired angle in radians
        index_left = int(desired_direction_index_left / self.angle_increment)
        desired_direction_index_right = 4.71  # Replace with desired angle in radians
        index_right = int(desired_direction_index_right / self.angle_increment)

        # Check if the index is within the valid range
        if 0 <= index_front < len(msg.ranges):
            # distance = Float64()
            distance = msg.ranges[index_front]
            distance_msg = Float64()
            distance_msg.data = float(distance)
            # if not math.isinf(distance):
            #     # Create a Float64 message instance
            #     distance_msg = Float64()
            #     distance_msg.data = distance

                # Publish the distance message
            self.front_distance_pub.publish(distance_msg)
            self.get_logger().info(f'Distance in desired direction: {distance_msg.data:.2f} meters')

            # print(f'Distance in desired direction: {distance:.2f} meters')
        
        if 0 <= index_left < len(msg.ranges):
            distance = msg.ranges[index_left]
            distance_msg = Float64()
            distance_msg.data = float(distance)
            # if not math.isinf(distance):
            #     # Create a Float64 message instance
            #     distance_msg = Float64()
            #     distance_msg.data = distance

            #     # Publish the distance message
            self.left_distance_pub.publish(distance_msg)
            self.get_logger().info(f'Distance in desired direction: {distance_msg.data:.2f} meters')

        
        if 0 <= index_right < len(msg.ranges):
            distance = msg.ranges[index_right]
            distance_msg = Float64()
            distance_msg.data = float(distance)
            # if not math.isinf(distance):
            #     # Create a Float64 message instance
            #     distance_msg = Float64()
            #     distance_msg.data = distance

                # Publish the distance message
            self.right_distance_pub.publish(distance_msg)
            self.get_logger().info(f'Distance in desired direction: {distance_msg.data:.2f} meters')

            
        # self.publisher_.publish(self.distance_sent)
            
        

def main():
    rclpy.init()
    lidar_direction_reader = LidarDirectionReader()
    rclpy.spin(lidar_direction_reader)
    lidar_direction_reader.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
