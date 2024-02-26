from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    urdf_path = LaunchConfiguration(
        'urdf_path',
        default=[FindPackageShare(package='my_robot_description'), '/urdf/my_bot.urdf.xacro']
    )

    rviz_config_path = LaunchConfiguration(
        'rviz_config_path',
        default=[FindPackageShare(package='my_robot_description'), '/rviz/config.rviz']
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'urdf_path',
            default_value=urdf_path,
            description='Path to URDF/XACRO file'
        ),
        DeclareLaunchArgument(
            'rviz_config_path',
            default_value=rviz_config_path,
            description='Path to RVIZ config file'
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{'robot_description': Command(['xacro ', urdf_path])}]
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz',
            output='screen',
            arguments=['-d', rviz_config_path]
        )
    ])