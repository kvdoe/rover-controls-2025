import rclpy
from interfaces.msg import StringDict
# from .client_src.arm import Arm # Import the original Arm Client
from .publisherTemplate import PublisherTemplate

class ArmPublisher(PublisherTemplate):
    def __init__(self):
        super().__init__('arm_publisher', 'arm_data', StringDict)            

    def getData(self):
        # return Arm.getLatest()
        return [
            ["MotorID", "Angle", "Power"], 
            ["0", "0", "0"], 

            ["CameraID", "Status"], 
            ["1", "1.0"], 
        ]

    def createMessage(self, data):
        msg = StringDict()
        msg.keys = data[0]
        msg.values = data[1]
        return msg

def main(args=None):
    rclpy.init(args=args)
    armPublisher = ArmPublisher()

    try:
        rclpy.spin(armPublisher)
    except KeyboardInterrupt:
        pass
    finally:
        armPublisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
