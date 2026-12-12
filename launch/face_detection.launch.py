from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('video_path', default_value='',
                              description='Path to a video file; empty = webcam'),
        Node(package='lab4_face_detection', executable='image_publisher_node.py',
             name='image_publisher', output='screen',
             parameters=[{'video_path': LaunchConfiguration('video_path')}]),
        Node(package='lab4_face_detection', executable='detection_node.py',
             name='detection_node', output='screen'),
    ])
