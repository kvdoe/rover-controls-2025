# from datetime import datetime
from typing import List
from dateutil import parser
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from interfaces.msg import StringDict, StringDict2
from datetime import datetime
# from interfaces.msg.Dict import Dict # doesn't work with current ros 2

class HealthTracker(Node):
    _datetime: datetime = None
    _gps: dict = None
    _camera: dict = None
    _battery: dict = None
    _drivebase: List[dict] = None
    _arm: dict = None
    _drill: dict = None

    def __init__(self):
        super().__init__('health_tracker')  # Initialize ROS 2 node
        self.create_subscription(StringDict, 'gps_data', self._gpsCallback, 10)
        self.create_subscription(StringDict, 'camera_data', self._cameraCallback, 10)
        self.create_subscription(StringDict, 'battery_data', self._batteryCallback, 10)
        self.create_subscription(StringDict2, 'drivebase_data', self._drivebaseCallback, 10)
        self.create_subscription(StringDict, 'arm_data', self._armCallback, 10)
        self.create_subscription(StringDict, 'drill_data', self._drillCallback, 10)

        # self.create_subscription(StringDict, 'test_data', self._testCallback, 10)

        # self.create_subscription(String, 'auto_data', self._autoCallback, 10)
        # self.create_subscription(String, 'base_station_data', self._baseStationCallback, 10)

        # self.create_subscription(String, 'led_data', self.Callback, 10)
        # self.create_subscription(String, '_data', self.Callback, 10)
        
        # ledControl.py
        # pySabertooth.py
        # roverLink.py
        # roverTeleop.py
        # serialtest.py

        self.get_logger().info("health_tracker Node Initialized")

    def _gpsCallback(self, msg):
        if msg.values[0] != "None":
            # HealthTracker._datetime = datetime.fromisoformat(msg.values[0][:-1]) # Remove the 'Z' at the end
            HealthTracker._datetime = parser.isoparse(msg.values[0])
            HealthTracker._gps = self._processData(msg.keys[1:], msg.values[1:])
            self.get_logger().info("GPS-Datetime: " + str(HealthTracker._datetime))
            self.get_logger().info("GPS: " + str(HealthTracker._gps))

    def _cameraCallback(self, msg):
        HealthTracker._camera = self._processData(msg.keys, msg.values)
        self.get_logger().info("BODY CAMERA: " + str(HealthTracker._camera))

    def _batteryCallback(self, msg):
        HealthTracker._battery = self._processData(msg.keys, msg.values)
        self.get_logger().info("BATTERY: " + str(HealthTracker._battery))

    def _drivebaseCallback(self, msg):
        motorL = self._processData(msg.keys1, msg.values1)
        motorR = self._processData(msg.keys2, msg.values2)
        HealthTracker._drivebase = [motorL, motorR]
        self.get_logger().info("DRIVEBASE: " + str(HealthTracker._drivebase))

    def _armCallback(self, msg):
        data = self._processData(msg.keys, msg.values)
        HealthTracker._arm = data
        self.get_logger().info("ARM: " + str(HealthTracker._arm))

    def _drillCallback(self, msg):
        data = self._processData(msg.keys, msg.values)
        HealthTracker._drill = data
        self.get_logger().info("DRILL: " + str(HealthTracker._drill))


    def _testCallback(self, msg):
        self.get_logger().info("TEST: \n" + str(msg.keys) + "\n" + str(msg.values))

    # def _autoCallback(self, msg):
    #     self.get_logger().info("AUTO: " + msg.data)

    # def _baseStationCallback(self, msg):
    #     self.get_logger().info("BASE STATION: " + msg.data)

    def _processData(self, keys, values):
        """Convert keys and values into a dictionary with appropriate types."""
        data = dict(zip(keys, values))
        for key in data.keys():
            temp = data[key]
            if data[key] == "None":
                data[key] = None
                continue
            try:
                data[key] = int(data[key])
                continue
            except ValueError: pass
            try:
                data[key] = float(data[key])
                continue
            except ValueError: pass

            if data[key] == "True":
                data[key] = True
                continue
            if data[key] == "False":
                data[key] = False
                continue
            
            print("Can't handle value:", temp, "for key:", key)
        return data

    def getAllData():
        return {
            'datetime': HealthTracker._datetime,
            'gps': HealthTracker._gps,
            'camera': HealthTracker._camera,
            'battery': HealthTracker._battery,
            'drivebase': HealthTracker._drivebase,
            'arm': HealthTracker._arm,
            'drill': HealthTracker._drill
        }

    def getDatetime():
        return HealthTracker._datetime

    def getGPSData():
        return HealthTracker._gps
    
    def getCameraData():
        return HealthTracker._camera
    
    def getBatteryData():
        return HealthTracker._battery
    
    def getDrivebaseData():
        return HealthTracker._drivebase
    
    def getArmData():
        return HealthTracker._arm
    
    def getDrillData():
        return HealthTracker._drill

def main(args=None):
    rclpy.init(args=args)
    node = HealthTracker()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
