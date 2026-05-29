import rclpy
from interfaces.msg import StringDict2
from .client_src.pySabertooth import Sabertooth  # Import the original DrivebaseClient
from .publisherTemplate import PublisherTemplate

class DrivebasePublisher(PublisherTemplate):
    def __init__(self):
        super().__init__('drivebase_publisher', 'drivebase_data', StringDict2)            

    def getData(self):
        return Sabertooth.getLatest()

    def createMessage(self, data):
        msg = StringDict2()
        msg.keys1 = data[0]
        msg.values1 = data[1]
        msg.keys2 = data[2]
        msg.values2 = data[3]
        return msg

def main(args=None):
    rclpy.init(args=args)
    drivebasePublisher = DrivebasePublisher()

    try:
        rclpy.spin(drivebasePublisher)
    except KeyboardInterrupt:
        pass
    finally:
        drivebasePublisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
