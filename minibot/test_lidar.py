import rclpy
from rclpy.node import Node

from std_msgs.msg import String
from sensor_msgs.msg import LaserScan

class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('minimal_subscriber')
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f"LaserScan Message:")
        self.get_logger().info(f"Header: {msg.header}")
        self.get_logger().info(f"Angle Min: {msg.angle_min}")
        self.get_logger().info(f"Angle Max: {msg.angle_max}")
        self.get_logger().info(f"Angle Increment: {msg.angle_increment}")
        self.get_logger().info(f"Range Min: {msg.range_min}")
        self.get_logger().info(f"Range Max: {msg.range_max}")
        self.get_logger().info(f"Ranges: {msg.ranges[:10]} ... (truncated)")  # Print first 10 ranges
        self.get_logger().info(f"Intensities: {msg.intensities[:10]} ... (truncated)")  # Print first 10 intensities


def main(args=None):
    rclpy.init(args=args)

    minimal_subscriber = MinimalSubscriber()

    rclpy.spin(minimal_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    minimal_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
