import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from geometry_msgs.msg import Twist
from gpsClient import GPSClient
import time

class GPSPublisher(Node):
    def __init__(self):
        super().__init__('gps_publisher')
        self.publisher_ = self.create_publisher(NavSatFix, 'Location', 10)
        self.twist_pub = self.create_publisher(Twist, 'gps_twist', 10)

        twist_msg=Twist()
        # Mark all fields as "unset"
        twist_msg.linear.x = -1.0
        twist_msg.linear.y = -1.0
        twist_msg.linear.z = -1.0
        twist_msg.angular.x = -1.0
        twist_msg.angular.y = -1.0
        twist_msg.angular.z = -1.0
        # Publish uninitialized Twist
        self.twist_pub.publish(twist_msg)

        self.gps_client = GPSClient()
        self.timer = self.create_timer(0.5, self.publish_gps_data)


    def publish_gps_data(self):
        gps_data = self.gps_client.getLatest()
        print(gps_data)
        if gps_data['lat']!=None:
            msg = NavSatFix()
            msg.latitude = float(gps_data['lat'])
            msg.longitude = float(gps_data['long'])
            #msg.altitude = float(gps_data['alt'])  # Set altitude to 0 if not available
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = "gps"

            self.publisher_.publish(msg)
            #self.get_logger().info(f'Published GPS Data: {msg.latitude}, {msg.longitude}')

            # Publish Twist (track as angular.z, optional speed as linear.x)
            twist_msg = Twist()
            if gps_data.get('track') is not None:
                # Assuming track is in degrees; convert to radians if needed
                twist_msg.angular.z = float(gps_data['track'])
            else:
                twist_msg.angular.z = float(-1)
            if gps_data.get('speed') is not None:
                twist_msg.linear.x = float(gps_data['speed'])  # speed in m/s
            else:
                twist_msg.linear.x = float(-1)

            self.twist_pub.publish(twist_msg)

def main(args=None):
    rclpy.init(args=args)
    gps_publisher = GPSPublisher()
    try:
        rclpy.spin(gps_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        gps_publisher.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    print("Starting gpsClientROS...")
    main()
