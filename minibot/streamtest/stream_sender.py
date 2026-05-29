import socket
import cv2
import pickle
import struct
import rclpy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from rclpy.node import Node

HOST = "10.42.0.1"
PORT = 5000

# Initialize ROS2 and create a node
rclpy.init()

class CameraStreamNode(Node):
    def __init__(self):
        super().__init__('camera_stream_node')
        
        # Setup CvBridge to convert ROS image messages to OpenCV format
        self.bridge = CvBridge()

        # Create a subscriber to the /TestCam topic
        self.subscription = self.create_subscription(
            Image,
            '/FrontCamera',
            self.image_callback,
            10
        )
        
        # Setup server socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((HOST, PORT))
        self.server_socket.listen(1)
        print("Waiting for client...")
        self.client_socket, _ = self.server_socket.accept()
        print("Client connected")

    def image_callback(self, msg):
        # Convert ROS Image message to OpenCV image
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")

        # Serialize the frame
        data = pickle.dumps(frame)
        
        # Pack with message size
        message = struct.pack("Q", len(data)) + data
        
        # Send the frame via socket
        self.client_socket.sendall(message)

    def cleanup(self):
        # Release resources
        self.client_socket.close()
        self.server_socket.close()

def main():
    node = CameraStreamNode()

    try:
        # Spin the ROS2 node so that it continuously receives messages
        rclpy.spin(node)
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        node.cleanup()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

