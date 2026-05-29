import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Int32MultiArray
import numpy as np
import cv2

class LaserToMap(Node):
    def __init__(self):
        super().__init__('laser_to_map')
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10)
        self.publisher = self.create_publisher(Int32MultiArray, '/latest_map', 10)
        
        # Parameters for map size
        self.map_size = 50  # 100x100 grid
        self.resolution = 0.25  # meters per cell
        self.max_range = 10.0  # meters (adjust based on your sensor)
        
        self.get_logger().info("LaserToMap node started.")

    def scan_callback(self, msg):
        """Convert LaserScan data to a 2D occupancy map."""
        # Initialize an empty map
        grid = np.zeros((self.map_size, self.map_size), dtype=np.uint8)

        # Get laser scan parameters
        angle_min = msg.angle_min
        angle_increment = msg.angle_increment
    
        min_valid_range = 0.75  # Ignore anything closer than this (e.g., antenna)

        # Convert polar to Cartesian and map to grid
        for i, r in enumerate(msg.ranges):
            if min_valid_range < r < self.max_range:
                angle = angle_min + i * angle_increment
                x = int((r * np.cos(angle)) / self.resolution + self.map_size // 2)
                y = int((r * np.sin(angle)) / self.resolution + self.map_size // 2)

                if 0 <= x < self.map_size and 0 <= y < self.map_size:
                    grid[y, x] = 255  # Mark occupied cell

        # Define a kernel for morphological operations
        erode_kernel = np.ones((2,2), np.uint8)
        dilate_kernel = np.ones((3,3), np.uint8)

        # Apply erosion followed by dilation (closing operation)
        # grid = cv2.erode(grid, erode_kernel, iterations=1)
        grid = cv2.dilate(grid, dilate_kernel, iterations=1)
        #grid = cv2.erode(grid, erode_kernel, iterations=1)

        # Flatten and publish the map
        msg_out = Int32MultiArray()
        msg_out.data = grid.flatten().tolist()
        self.publisher.publish(msg_out)


def main(args=None):
    rclpy.init(args=args)
    node = LaserToMap()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

