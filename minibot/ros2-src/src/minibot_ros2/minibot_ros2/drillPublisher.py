import rclpy
from interfaces.msg import StringDict
# from .client_src.drill import Drill # Import the original Drill Client
from .publisherTemplate import PublisherTemplate

class DrillPublisher(PublisherTemplate):
    def __init__(self):
        super().__init__('drill_publisher', 'drill_data', StringDict)            

    def getData(self):
        # return Drill.getLatest()
        return [
            ["MotorID", "Angle", "Power"], 
            ["1", "0", "0"]
        ]

    def createMessage(self, data):
        msg = StringDict()
        msg.keys = data[0]
        msg.values = data[1]
        return msg

def main(args=None):
    rclpy.init(args=args)
    drillPublisher = DrillPublisher()

    try:
        rclpy.spin(drillPublisher)
    except KeyboardInterrupt:
        pass
    finally:
        drillPublisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
