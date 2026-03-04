from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from launch.actions import (
    RegisterEventHandler,
    EmitEvent,
    LogInfo,
    SetEnvironmentVariable,
)
from launch.events import Shutdown
from launch.event_handlers import OnProcessExit

import launch.logging
import logging


def generate_launch_description():

    # Disable non-relevant logging
    logging.getLogger("launch").setLevel(logging.ERROR)
    logging.getLogger("launch_ros").setLevel(logging.ERROR)
    logging.getLogger("ros2-2").setLevel(logging.ERROR)

    bag_path = LaunchConfiguration("bag_path")
    bag_rate = LaunchConfiguration("bag_rate")
    image_topics = LaunchConfiguration("image_topics")
    frame_skip = LaunchConfiguration("frame_skip")
    save_path = LaunchConfiguration("save_path")

    declare_bag_path = DeclareLaunchArgument(
        "bag_path", default_value="", description="Path to the rosbag to play"
    )

    declare_bag_path = DeclareLaunchArgument(
        "bag_rate",
        default_value="8",
        description="Rate at which the rosbag is played. Setting it to high can lead to image loss. Consider the presense of many different image topics or high frequency topics.",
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
        parameters=[
            {
                "image_topics": image_topics,
                "frame_skip": frame_skip,
                "save_path": save_path,
            }
        ],
    )

    rosbag_play = ExecuteProcess(
        cmd=["ros2", "bag", "play", bag_path, "-r", bag_rate, "--log-level", "error"],
        output="screen",
    )

    shutdown_on_exit = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=rosbag_play,
            on_exit=[
                TimerAction(
                    actions=[EmitEvent(event=Shutdown(reason="Bag finished"))],
                    period=2.0,
                ),
            ],
        )
    )

    rosbag_start = TimerAction(actions=[rosbag_play], period=2.0)

    return LaunchDescription(
        [
            declare_bag_path,
            declare_save_path,
            declare_image_topics,
            image_saver_node,
            rosbag_start,
            shutdown_on_exit,
        ]
    )
