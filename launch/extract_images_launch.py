from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import os


def generate_launch_description():

    bag_path = LaunchConfiguration("bag_path")
    bag_rate = LaunchConfiguration("bag_rate")
    image_topics = LaunchConfiguration("image_topics")
    frame_skip = LaunchConfiguration("frame_skip")
    save_path = LaunchConfiguration("save_path")

    declare_bag_path = DeclareLaunchArgument(
        "bag_path", default_value="", description="Path to the rosbag to play"
    )

    declare_bag_path = DeclareLaunchArgument(
        "bag_rate", default_value="10", description="Rate at which the rosbag is played"
    )

    declare_save_path = DeclareLaunchArgument(
        "save_path", default_value=".", description="Directory to save imgs"
    )

    declare_save_path = DeclareLaunchArgument(
        "frame_skip",
        default_value="30",
        description="Skip every <frame_skip> images on each topic",
    )

    declare_image_topics = DeclareLaunchArgument(
        "image_topics",
        default_value="[image]",
        description="Image topics to extract",
    )

    image_saver_node = Node(
        package="image_extractor",
        executable="image_extractor_node.py",
        name="image_extractor_node",
        output="screen",
        parameters=[{"image_topics": image_topics, "frame_skip": frame_skip, "save_path" : save_path}],
    )

    # Delay bag playback so the subscriber is ready
    rosbag_play = TimerAction(
        period=2.0,
        actions=[
            ExecuteProcess(
                cmd=["ros2", "bag", "play", bag_path, "-r", bag_rate], output="screen"
            )
        ],
    )

    return LaunchDescription(
        [
            declare_bag_path,
            declare_save_path,
            declare_image_topics,
            rosbag_play,
            image_saver_node,
        ]
    )
