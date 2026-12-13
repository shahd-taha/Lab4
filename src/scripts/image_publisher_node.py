#!/usr/bin/env python3
# Reads a video file (or the webcam) and publishes every frame on /image_raw
import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        # leave video_path empty to use the webcam
        self.declare_parameter('video_path', '')
        self.declare_parameter('camera_index', 0)
        self.declare_parameter('fps', 30.0)
        self.declare_parameter('loop', True)

        self.video_path = self.get_parameter('video_path').value
        self.loop = self.get_parameter('loop').value

        if self.video_path:
            self.cap = cv2.VideoCapture(self.video_path)
        else:
            self.cap = cv2.VideoCapture(self.get_parameter('camera_index').value)

        if not self.cap.isOpened():
            self.get_logger().error('Could not open the video/camera')
            raise RuntimeError('no video source')

        self.pub = self.create_publisher(Image, '/image_raw', 10)
        fps = self.get_parameter('fps').value
        self.timer = self.create_timer(1.0 / fps, self.publish_frame)
        self.get_logger().info('Publishing on /image_raw')

    def publish_frame(self):
        ok, frame = self.cap.read()
        if not ok:
            # video ended, start again (only makes sense for files)
            if self.video_path and self.loop:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            else:
                self.get_logger().info('No more frames')
                self.timer.cancel()
            return

        # I fill the Image message by hand instead of using cv_bridge,
        # cv_bridge kept giving me numpy version problems
        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_optical_frame'
        msg.height = frame.shape[0]
        msg.width = frame.shape[1]
        msg.encoding = 'bgr8'
        msg.step = msg.width * 3
        msg.data = frame.tobytes()
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = ImagePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.cap.release()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
