# from launch import LaunchDescription
# from launch_ros.actions import Node

# def generate_launch_description():
#     return LaunchDescription([
#         Node(
#             package='minibot_ros2',
#             # node_namespace='gps_publisher',
#             node_executable='gps_publisher',
#             # node_name='gps_publisher', 
#             output='screen',
#             # emulate_tty=True
#         ),
#     ])

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch.substitutions import EnvironmentVariable
# from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'node_prefix',
            default_value=[EnvironmentVariable('USER'), '_'],
            description='Prefix for node names'),
        Node(
            node_name='health_tracker',
            package='minibot_ros2',
            node_executable='health_tracker',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        Node(
            node_name='gps_publisher',
            package='minibot_ros2',
            node_executable='gps_publisher',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        Node(
            node_name='camera_publisher',
            package='minibot_ros2',
            node_executable='camera_publisher',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        Node(
            node_name='battery_publisher',
            package='minibot_ros2',
            node_executable='battery_publisher',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        Node(
            node_name='drivebase_publisher',
            package='minibot_ros2',
            node_executable='drivebase_publisher',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        Node(
            node_name='arm_publisher',
            package='minibot_ros2',
            node_executable='arm_publisher',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        Node(
            node_name='drill_publisher',
            package='minibot_ros2',
            node_executable='drill_publisher',
            prefix=['stdbuf -o L'],         # Line-buffered output
            output="screen",
            # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        ),
        # Node(
        #     node_name='test_publisher',
        #     package='minibot_ros2',
        #     node_executable='test_publisher',
        #     prefix=['stdbuf -o L'],         # Line-buffered output
        #     output="screen",
        #     # parameters=[{'log_level': 'DEBUG'}],  # Set verbosity to DEBUG
        # ),
    ])
