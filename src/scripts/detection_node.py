#!/usr/bin/env python3
# Takes the images from /image_raw, finds faces with a Haar cascade and publishes
#   /image_with_detection  -> same image with green boxes
#   /raw_detection         -> the boxes as numbers (BBoxArray)
import os

import cv2
import numpy as np
import rclpy
from ament_index_python.packages import get_package_share_directory
from rclpy.node import Node
from sensor_msgs.msg import Image

from lab4_face_detection.msg import BBox, BBoxArray


class DetectionNode(Node):
    def __init__(self):
        super().__init__('detection_node')
        self.declare_parameter('scale_factor', 1.1)
        self.declare_parameter('min_neighbors', 5)
        self.declare_parameter('min_size', 40)
        # these two are only for the bonus pose
        self.declare_parameter('real_face_width_m', 0.16)
        self.declare_parameter('focal_length_px', 600.0)

        # the cascade file is copied into the package so it works on any machine
        share = get_package_share_directory('lab4_face_detection')
        path = os.path.join(share, 'resources', 'haarcascade_frontalface_default.xml')
        self.detector = cv2.CascadeClassifier(path)
        if self.detector.empty():
            self.get_logger().error('Could not load cascade from ' + path)
            raise RuntimeError('cascade not found')

        self.create_subscription(Image, '/image_raw', self.callback, 10)
        self.img_pub = self.create_publisher(Image, '/image_with_detection', 10)
        self.box_pub = self.create_publisher(BBoxArray, '/raw_detection', 10)
        self.get_logger().info('Waiting for images on /image_raw')

    def callback(self, msg):
        if msg.encoding not in ('bgr8', 'rgb8'):
            self.get_logger().error('Encoding %s not supported' % msg.encoding,
                                    throttle_duration_sec=5.0)
            return

        frame = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, 3).copy()
        if msg.encoding == 'rgb8':
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        size = self.get_parameter('min_size').value
        faces = self.detector.detectMultiScale(
            gray,
            scaleFactor=self.get_parameter('scale_factor').value,
            minNeighbors=self.get_parameter('min_neighbors').value,
            minSize=(size, size))

        result = BBoxArray()
        result.header = msg.header
        for (x, y, w, h) in faces:
            box = BBox()
            box.x, box.y, box.w, box.h = float(x), float(y), float(w), float(h)
            self.fill_pose(box, msg.width, msg.height)
            result.boxes.append(box)

            cv2.rectangle(frame, (int(x), int(y)), (int(x + w), int(y + h)), (0, 255, 0), 2)
            cv2.putText(frame, 'face %.2fm' % box.pose.position.z, (int(x), max(int(y) - 8, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        self.box_pub.publish(result)

        out = Image()
        out.header = msg.header
        out.height, out.width = frame.shape[:2]
        out.encoding = 'bgr8'
        out.step = out.width * 3
        out.data = frame.tobytes()
        self.img_pub.publish(out)

    def fill_pose(self, box, img_w, img_h):
        # Bonus: rough position of the face using the pinhole camera formula.
        # distance = focal_length * real_width / width_in_pixels
        # Orientation is not estimated so it stays as identity.
        f = self.get_parameter('focal_length_px').value
        real_w = self.get_parameter('real_face_width_m').value
        z = f * real_w / max(box.w, 1.0)
        cx = box.x + box.w / 2.0
        cy = box.y + box.h / 2.0
        box.pose.position.x = (cx - img_w / 2.0) * z / f
        box.pose.position.y = (cy - img_h / 2.0) * z / f
        box.pose.position.z = z
        box.pose.orientation.w = 1.0


def main():
    rclpy.init()
    node = DetectionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
