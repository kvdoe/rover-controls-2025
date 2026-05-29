import rclpy
from interfaces.msg import StringDict
# from .client_src.cameraClient import CameraClient  # Import the original CameraClient
from .client_src.camera_sender import check_camera_status  # Import the new CameraManager
from .publisherTemplate import PublisherTemplate

class CameraPublisher(PublisherTemplate):
    def __init__(self):
        super().__init__('camera_publisher', 'camera_data', StringDict)
        # self.cameraClient = CameraClient()

    def getData(self):
        return [
            ["ID", "Status"], 
            ["1", str(check_camera_status())]
        ]

    def createMessage(self, data):
        msg = StringDict()
        msg.keys = data[0]
        msg.values = data[1]
        return msg

def main(args=None):
    rclpy.init(args=args)
    cameraPublisher = CameraPublisher()

    try:
        rclpy.spin(cameraPublisher)
    except KeyboardInterrupt:
        pass
    finally:
        cameraPublisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
