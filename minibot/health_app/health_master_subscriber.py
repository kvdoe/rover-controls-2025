import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import NavSatFix
from healthStruct import Location, Battery, BodyCamera, DriveMotor, Accessory
from health_server import HealthLogUpdater
import json

class HealthMasterSubscriber(Node):
    def __init__(self):
        super().__init__('health_master_subscriber')
        self.subscription_location = self.create_subscription(
            NavSatFix,
            '/Location',
            self.listener_location_callback,
            10)
        
        self.subscription_battery = self.create_subscription(
            String,
            '/Battery',
            self.listener_battery_callback,
            10)

        self.subscription_camera = self.create_subscription(
            String,
            '/Camera',
            self.listener_camera_callback,
            10)

        self.subscription_motor = self.create_subscription(
            String,
            '/Motor',
            self.listener_motor_callback,
            10)

        self.subscription_accessory = self.create_subscription(
            String,
            '/Accessory',
            self.listener_accessory_callback,
            10)
        
        print("... Starting ...")

        self.health_log_updater = HealthLogUpdater()
        
        self.health_log_updater.start_background_server()
        

    def listener_location_callback(self, msg):
        # Extract information from msg, assuming it's in JSON format
        data = msg
        latitude = data.latitude
        longitude = data.longitude
        velocity = -1 #,data['Velocity']
        track = -1 #data['Track']
        constellation_size = -1 #data['constellationSize']
        #print((latitude, longitude))

        self.health_log_updater.update_location(latitude, longitude, velocity, track, constellation_size)
        self.get_logger().info(f"Location updated: {self.health_log_updater._location}")

    def listener_battery_callback(self, msg):
        data = json.loads(msg.data)
        voltage = data['Voltage']
        percentage = data['Percentage']

        # self.health_log_updater.update_battery(voltage, percentage)
        # self.get_logger().info(f"Battery updated: {self.health_log_updater._battery}")

    def listener_camera_callback(self, msg):
        data = json.loads(msg.data)
        camera_id = data['CameraID']
        status = data['Status']

        # self.health_log_updater.update_body_camera(camera_id, status)
        # self.get_logger().info(f"Body Camera updated: {self.health_log_updater._body_cameras}")

    def listener_motor_callback(self, msg):
        data = json.loads(msg.data)
        motor_id = data['MotorId']
        angle = data['Angle']
        power = data['Power']

        # self.health_log_updater.update_drive_motor(motor_id, angle, power)
        # self.get_logger().info(f"Drive Motor updated: {self.health_log_updater._drive_motors}")

    def listener_accessory_callback(self, msg):
        data = json.loads(msg.data)
        accessory_name = data['AccessoryName']
        motors = [DriveMotor(**motor) for motor in data['Motors']]
        cameras = [BodyCamera(**camera) for camera in data['Cameras']]

        # self.health_log_updater.update_accessory(accessory_name, motors, cameras)
        # self.get_logger().info(f"Accessory updated: {self.health_log_updater._accessories}")

def main(args=None):
    rclpy.init(args=args)

    health_master_subscriber = HealthMasterSubscriber()

    rclpy.spin(health_master_subscriber)

    health_master_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
