"""Launch the FROBI planner and checker nodes together.

The planner proposes a START -> STOP path on the topic `frobi/path`;
the checker verifies every path it receives and logs PASS / FAIL.
Planner proposes, checker verifies — now as two ROS 2 processes.
"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='frobi_planner',
            executable='planner_node',
            name='frobi_planner',
            output='screen',
        ),
        Node(
            package='frobi_planner',
            executable='checker_node',
            name='frobi_checker',
            output='screen',
        ),
    ])
