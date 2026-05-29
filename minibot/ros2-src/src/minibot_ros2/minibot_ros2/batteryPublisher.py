import rclpy
from interfaces.msg import StringDict
# from .client_src.batteryClient import BatteryClient  # Import the original BatteryClient
from .publisherTemplate import PublisherTemplate

class BatteryPublisher(PublisherTemplate):
    def __init__(self):
        super().__init__('battery_publisher', 'battery_data', StringDict)
        # self.batteryClient = BatteryClient()

    def getData(self):
        # return self.batteryClient.getLatest()
        return [
            ['battery_level'], 
            ['TEST%'], 
        ]

    def createMessage(self, data):
        msg = StringDict()
        msg.keys = data[0]
        msg.values = data[1]
        return msg

def main(args=None):
    rclpy.init(args=args)
    batteryPublisher = BatteryPublisher()

    try:
        rclpy.spin(batteryPublisher)
    except KeyboardInterrupt:
        pass
    finally:
        # batteryPublisher.batteryClient.signal = False  # Stop the battery client thread
        batteryPublisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
