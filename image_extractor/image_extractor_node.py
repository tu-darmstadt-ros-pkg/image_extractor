#! /usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge
import cv2
import numpy as np

class ImageExtractor(Node):
    def __init__(self):
        super().__init__('image_extractor')

        self.declare_parameter('save_path', '.')
        self.declare_parameter('image_topics', [""])
        self.declare_parameter('frame_skip', 5) # Only save every nth frame

        self.save_path = self.get_parameter('save_path').get_parameter_value().string_value
        self.image_topics = self.get_parameter('image_topics').get_parameter_value().string_array_value
        self.frame_skip = self.get_parameter('frame_skip').get_parameter_value().integer_value

        self.get_logger().info("Saving images to {}".format(self.save_path))

        if self.frame_skip == 0:
            self.save_all_frames = True
            self.get_logger().info("Saving every frame")
        else:
            self.save_all_frames = False
            self.get_logger().info("Saving only every {}th frame".format(self.frame_skip))

        self.topic_is_compressed = [topic.endswith('/compressed') for topic in self.image_topics]

        self.get_logger().info("Extracting imgs from: ")
        for topic, is_compressed in zip(self.image_topics, self.topic_is_compressed):
            self.get_logger().info("{} [{}]".format(topic, "compressed" if is_compressed else "uncompressed"))

            self.img_subs_ = self.create_subscription(
                CompressedImage if is_compressed else Image,
                topic,
                self.make_img_cb(is_compressed),
                10
            )
        self.bridge = CvBridge()

        self.total_count = 0
        self.total_frames = 0

    def __del__(self):
        self.get_logger().info("Bag contained {} frames, {} were saved to file".format(self.total_frames, self.total_count))

    def make_img_cb(self, is_compressed):

        def img_cb(msg):
            self.total_frames +=1

            if not self.save_all_frames and img_cb.count % self.frame_skip != 0:
                img_cb.count += 1
                return
            
            desired_encoding : str = msg.encoding
            # Account for cv2 swapping color encoding
            if desired_encoding.startswith("rgb"):
                desired_encoding = "bgr" + desired_encoding.split("rgb")[1]

            if not is_compressed:
                cv_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding)

            else:
                np_arr = np.frombuffer(msg.data, dtype=np.uint8)
                cv_img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            cv2.imwrite(f'{self.save_path}{self.total_count:06d}.png', cv_img)
            self.total_count += 1
            img_cb.count += 1

        img_cb.count = 0

        return img_cb

def main():
    rclpy.init()
    node = ImageExtractor()
    rclpy.spin(node)

if __name__ == '__main__':
    main()