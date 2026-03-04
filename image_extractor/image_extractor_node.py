#! /usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge
import cv2
import numpy as np

import logging

import sys
sys.stdout.reconfigure(line_buffering=True)  # Python 3.7+


class ImageExtractor(Node):
    def __init__(self):
        super().__init__("image_extractor")

        self.declare_parameter("save_path", ".")
        self.declare_parameter("image_topics", [""])
        self.declare_parameter("frame_skip", 5)  # Only save every nth frame

        self.save_path = (
            self.get_parameter("save_path").get_parameter_value().string_value
        )
        self.image_topics = (
            self.get_parameter("image_topics").get_parameter_value().string_array_value
        )
        self.frame_skip = (
            self.get_parameter("frame_skip").get_parameter_value().integer_value
        )

        self.log_info("Saving images to {}".format(self.save_path))

        if self.frame_skip == 0:
            self.save_all_frames = True
            self.log_info("Saving every frame")
        else:
            self.save_all_frames = False
            self.log_info("Saving only every {}th frame".format(self.frame_skip))

        self.topic_is_compressed = [
            topic.endswith("/compressed") for topic in self.image_topics
        ]

        self.log_info("Extracting imgs from: ")
        for topic, is_compressed in zip(self.image_topics, self.topic_is_compressed):
            self.log_info(
                "{} [{}]".format(
                    topic, "compressed" if is_compressed else "uncompressed"
                )
            )

            self.img_subs_ = self.create_subscription(
                CompressedImage if is_compressed else Image,
                topic,
                self.make_img_cb(is_compressed),
                10,
            )
        self.bridge = CvBridge()

        self.total_count = 0
        self.total_frames = 0

    def log_info(self, msg):
        # ANSI escape codes: \033[<style>;<fg>;<bg>m ... \033[0m
        GREEN = "\033[32m"
        RESET = "\033[0m"
        # Use regular printing for better readability
        print(f"{GREEN}{msg}{RESET}")

    def make_img_cb(self, is_compressed):

        def img_cb(msg):
            self.total_frames += 1

            if not self.save_all_frames and img_cb.count % self.frame_skip != 0:
                img_cb.count += 1
                return

            desired_encoding: str = msg.encoding
            # Account for cv2 swapping color encoding
            if desired_encoding.startswith("rgb"):
                desired_encoding = "bgr" + desired_encoding.split("rgb")[1]

            if not is_compressed:
                cv_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding)

            else:
                np_arr = np.frombuffer(msg.data, dtype=np.uint8)
                cv_img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            cv2.imwrite(f"{self.save_path}{self.total_count:06d}.png", cv_img)
            self.total_count += 1
            img_cb.count += 1

        img_cb.count = 0

        return img_cb


def main():
    rclpy.init()
    node = ImageExtractor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        GREEN = "\033[32m"
        RESET = "\033[0m"
        print(
            f"{GREEN}Received {node.total_frames} frames, {node.total_count} i.e. {round(100 * node.total_count/node.total_frames)}% were saved to file{RESET}"
        )
    finally:
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
