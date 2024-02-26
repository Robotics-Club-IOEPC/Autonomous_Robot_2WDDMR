from launch import LaunchDescription
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.actions import Node
from launch.substitutions import Command
import os
from launch.actions import TimerAction
from ament_index_python.packages import get_package_share_path


def generate_launch_description():
    navigation_config_path = os.path.join(
        get_package_share_path('navigation_'), 'config')
    arduino_bridge_node = Node(
        package="arduino_bridge",
        executable="arduino_bridge"
    )
    rplidar_node = Node(
        package="rplidar_ros",
        executable="rplidar_node",
        parameters=[
            {"channel_type": "serial"},
            {"serial_port": "/dev/ttyUSB0"},
            {"serial_baudrate": 115200},
            {"frame_id": "laser"},
            {"inverted": False},
            {"angle_compensate": True},
            {"scan_mode": "Sensitivity"}
        ]
    )
    broadcaster_node = Node(
        package="broadcaster",
        executable="broadcast"

    )

    # cartographer_first = Node(
    #     package='cartographer_ros',
    #     executable='cartographer_node',
    #     name='mapping_node',
    #     output='screen',
    #     arguments=['-configuration_directory', navigation_config_path,'-configuration_basename','turtlebot3_lds_2d.lua']

    #     )
    # cartographer_second =Node(
    #     package='cartographer_ros',
    #     executable='cartographer_occupancy_grid_node',
    #     name='occupancy_node',
    #     output='screen'

    #     )

    # urdf_path = os.path.join(get_package_share_path('my_robot_description'),
    #                          'urdf', 'my_bot.urdf.xacro')
    # rviz_config_path = os.path.join(get_package_share_path('my_robot_description'),
    #                                 'rviz', 'confg.rviz')

    # robot_description = ParameterValue(Command(['xacro ', urdf_path]), value_type=str)

    # robot_state_publisher_node = Node(
    #     package="robot_state_publisher",
    #     executable="robot_state_publisher",
    #     parameters=[{'robot_description': robot_description}]
    # )

    # joint_state_publisher_gui_node = Node(
    #     package="joint_state_publisher_gui",
    #     executable="joint_state_publisher_gui"
    # )

    # rviz2_node = Node(
    #     package="rviz2",
    #     executable="rviz2",
    #     arguments=['-d', rviz_config_path]
    # )

    return LaunchDescription([
        arduino_bridge_node,
        TimerAction(
            period=25.0,  # Delay in seconds before launching the node
            actions=[
                # broadcaster_node,
                rplidar_node,
                # cartographer_first,
                # cartographer_second
            ]
        ),
    ])
