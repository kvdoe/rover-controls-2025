import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
import struct
import math
import numpy as np
import matplotlib.pyplot as plt

# Define data types for the PointCloud2 fields
_DATATYPES = {
    1: ('b', 1),   # INT8
    2: ('B', 1),   # UINT8
    3: ('h', 2),   # INT16
    4: ('H', 2),   # UINT16
    5: ('i', 4),   # INT32
    6: ('I', 4),   # UINT32
    7: ('f', 4),   # FLOAT32
    8: ('d', 8),   # FLOAT64
}

class PointCloudVisualizer(Node):
    def __init__(self):
        super().__init__('pointcloud_visualizer')
        self.subscription = self.create_subscription(
            PointCloud2,
            '/inflated_scan',  # Topic name where PointCloud2 data is published
            self.listener_callback,
            10)
        self.subscription  # Prevent unused variable warning

    def listener_callback(self, msg):
        # Extract points from PointCloud2 message
        points = self.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        
        x_points = []
        y_points = []
        for point in points:
            x_points.append(point[0])
            y_points.append(point[1])

        # Convert lists to numpy arrays for easier handling
        x_points = np.array(x_points)
        y_points = np.array(y_points)

        # Visualize the point cloud in 2D using Matplotlib
        self.visualize_points(x_points, y_points)

    def read_points(self, cloud, field_names=None, skip_nans=False):
        """
        Manually read points from a PointCloud2 message.
        """
        fmt = self._get_struct_fmt(cloud.is_bigendian, cloud.fields, field_names)
        width, height, point_step, row_step, data, isnan = cloud.width, cloud.height, cloud.point_step, cloud.row_step, cloud.data, math.isnan
        unpack_from = struct.Struct(fmt).unpack_from

        points = []
        for v in range(height):
            offset = row_step * v
            for u in range(width):
                p = unpack_from(data, offset)
                if skip_nans and any(isnan(val) for val in p):
                    continue
                points.append(p)
                offset += point_step
        return points

    def _get_struct_fmt(self, is_bigendian, fields, field_names=None):
        """
        Generate the struct format for the PointCloud2 message.
        """
        fmt = '>' if is_bigendian else '<'

        offset = 0
        for field in (f for f in sorted(fields, key=lambda f: f.offset) if field_names is None or f.name in field_names):
            if offset < field.offset:
                fmt += 'x' * (field.offset - offset)
                offset = field.offset
            datatype_fmt, datatype_length = _DATATYPES[field.datatype]
            fmt    += field.count * datatype_fmt
            offset += field.count * datatype_length

        return fmt

    def visualize_points(self, x_points, y_points):
        plt.clf()  # Clear the previous plot
        plt.scatter(x_points, y_points, s=1, color='blue')  # Plot the points
        plt.scatter(0, 0, s=50, color='red', label='Origin')  # Plot the points
        plt.xlim([-10, 10])  # Adjust based on your environment
        plt.ylim([-10, 10])  # Adjust based on your environment
        plt.xlabel('X [m]')
        plt.ylabel('Y [m]')
        plt.title('Inflated 2D Point Cloud')
        plt.grid(True)
        plt.pause(0.01)  # Pause to update the plot

def main(args=None):
    rclpy.init(args=args)
    node = PointCloudVisualizer()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
