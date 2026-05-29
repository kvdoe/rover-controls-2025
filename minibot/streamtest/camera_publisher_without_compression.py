import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class CameraPublisher(Node):
    def __init__(self, device_path):
        super().__init__('camera_publisher')
        self.publisher_ = self.create_publisher(Image, '/FrontCamera', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)  # 10 Hz
        self.bridge = CvBridge()

        # Open video capture
        self.capture = cv2.VideoCapture(device_path)
        if not self.capture.isOpened():
            self.get_logger().error(f"Failed to open video device: {device_path}")
            raise RuntimeError(f"Failed to open video device: {device_path}")

    def timer_callback(self):
        ret, frame = self.capture.read()
        if not ret:
            self.get_logger().error("Failed to capture frame")
            return

        # Convert frame to ROS Image message
        image_msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        self.publisher_.publish(image_msg)

    def __del__(self):
        self.capture.release()

def main(args=None):
    rclpy.init(args=args)
    device_path = 1 #'/dev/video1'  # Change to '/dev/video0' if using device path
    node = CameraPublisher(device_path)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

