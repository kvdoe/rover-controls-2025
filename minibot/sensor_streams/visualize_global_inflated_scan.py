import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs.msg import NavSatFix  # Import NavSatFix for GPS data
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
        
        # Subscription to PointCloud2 data
        self.subscription = self.create_subscription(
            PointCloud2,
            '/inflated_scan',  # Topic name where PointCloud2 data is published
            self.listener_callback,
            10)
        
        # Subscription to NavSatFix data for location (latitude and longitude)
        self.location_subscription = self.create_subscription(
            NavSatFix,
            '/Location',  # Topic name where NavSatFix data is published
            self.location_callback,
            10)
        
        # To store the origin (latitude, longitude)
        self.origin_lat = None
        self.origin_lon = None

        self.target_lat = 32.733114
        self.target_lon = -97.113264

        # The angle to target (in radians)
        self.angle_to_target = 0.0  # Example: 45 degrees (pi/4 radians)	
        self.heading = 180  # Example: 45 degrees (pi/4 radians)

        self.subscription  # Prevent unused variable warning
        
        # Set up interactive mode for plotting
        plt.ion()
        self.fig, self.ax = plt.subplots()
        self.ax.set_xlabel('X [m]')
        self.ax.set_ylabel('Y [m]')
        self.ax.set_title('Inflated 2D Point Cloud')
        self.ax.grid(True)

    def location_callback(self, msg):
        # Extract latitude and longitude from the NavSatFix message
        self.origin_lat = msg.latitude
        self.origin_lon = msg.longitude
        self.angle_to_target = math.pi/2+math.atan2(-self.target_lat+self.origin_lat,-self.target_lon+self.origin_lon)
        self.get_logger().info(f"Origin set to lat: {self.origin_lat}, lon: {self.origin_lon}")

    def listener_callback(self, msg):
        if self.origin_lat is None or self.origin_lon is None:
            self.get_logger().warn("Waiting for location data to set origin.")
            return
        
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

        # Clear the previous plot
        self.ax.clear()

        # Adjust the point cloud to use the current lat, lon as the origin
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
        # Plot the points
        self.ax.scatter(x_points, y_points, s=1, color='blue')  # Plot the points
        
        # Plot the origin based on the current latitude and longitude
        self.ax.scatter(0, 0, s=50, color='red', label=f'Origin (Lat: {self.origin_lat}, Lon: {self.origin_lon})')  
        
        # Add an arrow at angle self.angle_to_target (from the origin)
        arrow_length = 5  # Adjust the length of the arrow
        dx = arrow_length * math.cos(self.angle_to_target)
        dy = arrow_length * math.sin(self.angle_to_target)
        
        # Add the arrow
        self.ax.quiver(0, 0, dx, dy, angles='xy', scale_units='xy', scale=1, color='yellow', label=f'Angle: {self.angle_to_target:.2f} rad')

        heading_arrow_length = 1  # Adjust the length of the arrow
        head_dx = heading_arrow_length * math.cos(self.heading)
        head_dy = heading_arrow_length * math.sin(self.heading)
        
        # Add the arrow
        self.ax.quiver(0, 0, head_dx, head_dy, angles='xy', scale_units='xy', scale=1, color='green', label=f'heading:{self.heading}')
        
        # Set axis limits and legend
        self.ax.set_xlim([-10, 10])  # Adjust based on your environment
        self.ax.set_ylim([-10, 10])  # Adjust based on your environment
        self.ax.legend()

        # Update the plot
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()

def main(args=None):
    rclpy.init(args=args)
    node = PointCloudVisualizer()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()

