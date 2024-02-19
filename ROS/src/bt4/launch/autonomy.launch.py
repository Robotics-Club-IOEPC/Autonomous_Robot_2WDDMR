from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    autonomy_node_cmd = Node(
        package='bt4',
        executable="bt4",
        name="autonomy_node",
    )

    ld = LaunchDescription()

    # Add the commands to the launch description
    ld.add_action(autonomy_node_cmd)

    return ld