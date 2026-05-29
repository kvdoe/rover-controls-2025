import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray
import numpy as np
import matplotlib.pyplot as plt

class MapVisualizer(Node):
    def __init__(self):
        super().__init__('map_visualizer')
        self.subscription = self.create_subscription(
            Int32MultiArray,
            '/latest_map',
            self.map_callback,
            10)
        
        self.fig, self.ax = plt.subplots()
        self.map_size = 50  # Should match the publisher's map size
        self.get_logger().info("MapVisualizer node started.")

    def map_callback(self, msg):
        """Callback to process and visualize the map."""
        grid = np.array(msg.data).reshape((self.map_size, self.map_size))

        self.ax.clear()
    
        # Display the grid with the origin at the center
        extent = [self.map_size // 2, -self.map_size // 2, -self.map_size // 2, self.map_size // 2]
        self.ax.imshow(np.flipud(grid), cmap='gray_r', extent=extent)

        # Add a red dot at the center of the grid (true origin)
        center_x = 0
        center_y = 0
        self.ax.scatter(center_x, center_y, color='red', s=50, label="Origin")

        self.ax.set_title("Laser Scan Map")
        self.ax.set_xlabel("X-axis")
        self.ax.set_ylabel("Y-axis")
        self.ax.legend()

        plt.pause(0.1)  # Non-blocking update



def main(args=None):
    rclpy.init(args=args)
    node = MapVisualizer()
    plt.ion()  # Enable interactive mode
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

