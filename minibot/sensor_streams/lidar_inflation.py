import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, PointCloud2, PointField
import numpy as np
import struct

class LidarInflation(Node):
    def __init__(self):
        super().__init__('lidar_inflation')
        self.subscription = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.publisher = self.create_publisher(PointCloud2, '/inflated_scan', 10)
        self.robot_radius = 0.75  # Adjust based on your robot size

    def scan_callback(self, msg):
        angles = np.linspace(msg.angle_min, msg.angle_max, len(msg.ranges))
        ranges = np.array(msg.ranges)

        # Convert LiDAR to Cartesian (x, y)
        x = ranges * np.cos(angles)
        y = ranges * np.sin(angles)

        # Inflate obstacles
        inflated_x, inflated_y = self.inflate_obstacles(x, y)

        # Publish as PointCloud2
        self.publish_pointcloud(inflated_x, inflated_y)

    def inflate_obstacles(self, x, y):
        """Expands each obstacle by robot radius."""
        inflated_x, inflated_y = [], []
        for i in range(len(x)):
            for angle in np.linspace(0, 2 * np.pi, 8):  # Circular expansion
                inflated_x.append(x[i] + self.robot_radius * np.cos(angle))
                inflated_y.append(y[i] + self.robot_radius * np.sin(angle))
        return np.array(inflated_x), np.array(inflated_y)

    def publish_pointcloud(self, x, y):
        """Publishes the inflated points as a PointCloud2 message."""
        cloud_msg = PointCloud2()
        cloud_msg.header.frame_id = "laser_frame"  # Set your LiDAR frame
        cloud_msg.height = 1
        cloud_msg.width = len(x)

        cloud_msg.fields = [
            PointField(name="x", offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name="y", offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name="z", offset=8, datatype=PointField.FLOAT32, count=1),
        ]
        cloud_msg.is_bigendian = False
        cloud_msg.point_step = 12  # Each point has 3 floats (4 bytes each)
        cloud_msg.row_step = cloud_msg.point_step * len(x)
        cloud_msg.is_dense = True

        # Pack the data into binary format
        points = []
        for i in range(len(x)):
            points.append(struct.pack("fff", x[i], y[i], 0.0))  # (x, y, z=0)
        cloud_msg.data = b"".join(points)

        self.publisher.publish(cloud_msg)

def main(args=None):
    rclpy.init(args=args)
    node = LidarInflation()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()

