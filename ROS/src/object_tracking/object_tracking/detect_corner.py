# Copyright 2023 Josh Newans
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import rclpy
from rclpy.node import Node
from sensor_msgs.msg        import Image
from geometry_msgs.msg      import Point
from cv_bridge              import CvBridge, CvBridgeError
import object_tracking.Image_Processing as proc

class DetectCorner(Node):

    def __init__(self):
        super().__init__('detect_corner')

        self.get_logger().info('Looking for the ball...')
        self.image_sub = self.create_subscription(Image,"/image_in",self.callback,rclpy.qos.QoSPresetProfiles.SENSOR_DATA.value)
        self.image_out_pub = self.create_publisher(Image, "/image_out_corner", 1)
        self.image_tuning_pub_list = [  self.create_publisher(Image, "/corner_tuning_0", 1),
                                        self.create_publisher(Image, "/corner_tuning_1", 1),
                                        self.create_publisher(Image, "/corner_tuning_2", 1),
                                        self.create_publisher(Image, "/corner_tuning_3", 1)
                                    ]  
        self.ball_pub_list  = [ self.create_publisher(Point,"/detected_corner_0",1),
                                self.create_publisher(Point,"/detected_corner_1",1),
                                self.create_publisher(Point,"/detected_corner_2",1),
                                self.create_publisher(Point,"/detected_corner_3",1)
                               ]

        self.objects = 4
        self.corner = 4
        self.declare_parameter('tuning_mode', False)

        self.declare_parameter("x_min",0)
        self.declare_parameter("x_max",100)
        self.declare_parameter("y_min",0)
        self.declare_parameter("y_max",100)
        for i in range(self.objects):
            self.declare_parameter(f"h_min_{i}",0)
            self.declare_parameter(f"h_max_{i}",180)
            self.declare_parameter(f"s_min_{i}",0)
            self.declare_parameter(f"s_max_{i}",255)
            self.declare_parameter(f"v_min_{i}",0)
            self.declare_parameter(f"v_max_{i}",255)
            self.declare_parameter(f"sz_min_{i}",0)
            self.declare_parameter(f"sz_max_{i}",100)
            
        
        self.tuning_mode = self.get_parameter('tuning_mode').get_parameter_value().bool_value
        self.tuning_params = {
            'x_min': self.get_parameter('x_min').get_parameter_value().integer_value,
            'x_max': self.get_parameter('x_max').get_parameter_value().integer_value,
            'y_min': self.get_parameter('y_min').get_parameter_value().integer_value,
            'y_max': self.get_parameter('y_max').get_parameter_value().integer_value
        }
        for i in range(self.objects):
                self.tuning_params[f'h_min_{i}'] = self.get_parameter(f'h_min_{i}').get_parameter_value().integer_value
                self.tuning_params[f'h_max_{i}'] = self.get_parameter(f'h_max_{i}').get_parameter_value().integer_value
                self.tuning_params[f's_min_{i}'] = self.get_parameter(f's_min_{i}').get_parameter_value().integer_value
                self.tuning_params[f's_max_{i}'] = self.get_parameter(f's_max_{i}').get_parameter_value().integer_value
                self.tuning_params[f'v_min_{i}'] = self.get_parameter(f'v_min_{i}').get_parameter_value().integer_value
                self.tuning_params[f'v_max_{i}'] = self.get_parameter(f'v_max_{i}').get_parameter_value().integer_value 
                self.tuning_params[f'h_min_{i}'] = self.get_parameter(f'h_min_{i}').get_parameter_value().integer_value
                self.tuning_params[f'sz_min_{i}'] = self.get_parameter(f'sz_min_{i}').get_parameter_value().integer_value
                self.tuning_params[f'sz_max_{i}'] = self.get_parameter(f'sz_max_{i}').get_parameter_value().integer_value
            

        self.bridge = CvBridge()

        if(self.tuning_mode):
            proc.create_tuning_window(self.tuning_params,self.objects)

    def callback(self,data):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        except CvBridgeError as e:
            print(e)

        try:
            if (self.tuning_mode):
                self.tuning_params = proc.get_tuning_params(self.objects)

            keypoints_norm, out_image, tuning_image = proc.find_object(cv_image, self.tuning_params,self.objects)

            img_to_pub = self.bridge.cv2_to_imgmsg(out_image, "bgr8")
            img_to_pub.header = data.header
            self.image_out_pub.publish(img_to_pub)

            for i in range(self.objects):
                img_to_pub = self.bridge.cv2_to_imgmsg(tuning_image[i], "bgr8")
                img_to_pub.header = data.header
                self.image_tuning_pub_list[i].publish(img_to_pub)

            point_out = Point()

            # Keep the biggest point
            # They are already converted to normalised coordinates
            for j in range(self.objects):
                for i, kp in enumerate(keypoints_norm[j]):
                    x = kp.pt[0]
                    y = kp.pt[1]
                    s = kp.size
                    if(i == 0):
                        self.get_logger().info(f"Pt {i}: ({x},{y},{s})")

                    if (s > point_out.z):                    
                        point_out.x = x
                        point_out.y = y
                        point_out.z = s

                if (point_out.z > 0):
                    self.ball_pub_list[j].publish(point_out) 
        except CvBridgeError as e:
            print(e)  


def main(args=None):

    rclpy.init(args=args)

    detect_corner = DetectCorner()
    while rclpy.ok():
        rclpy.spin_once(detect_corner)
        proc.wait_on_gui()

    detect_corner.destroy_node()
    rclpy.shutdown()