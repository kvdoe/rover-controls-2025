import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
#from imuServer import imuServer
from accelTest import imuServer
import time

class IMUPublisher(Node):
    def __init__(self):
        super().__init__('imu_publisher')
        self.publisher_ = self.create_publisher(Imu, 'Imu', 10)
        self.imu_client = imuServer()
        self.timer = self.create_timer(0.5, self.publish_imu_data)


    def publish_imu_data(self):
        kalmanX, kalmanY, kalmanZ, accX, accY, accZ = self.imu_client.getLatest()

        #https://docs.ros.org/en/noetic/api/sensor_msgs/html/msg/Imu.html
        msg = Imu()
        msg.orientation.x = kalmanX
        msg.orientation.y = kalmanY
        msg.orientation.z = kalmanZ
        #msg.longitude = float(gps_data['long'])
        #msg.altitude = float(gps_data['alt'])  # Set altitude to 0 if not available
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "imu"
        self.publisher_.publish(msg)
        self.get_logger().info(f'Published IMU Data: {msg.orientation}')

def main(args=None):
    rclpy.init(args=args)
    imu_publisher = IMUPublisher()
    try:
        rclpy.spin(imu_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        imu_publisher.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    print("Starting imuClientROS...")
    main()
