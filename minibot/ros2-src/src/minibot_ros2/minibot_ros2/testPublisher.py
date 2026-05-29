import rclpy
from interfaces.msg import StringDict
from .client_src.gpsClient import GPSClient  # Import the original GPSClient
from .publisherTemplate import PublisherTemplate

class TestPublisher(PublisherTemplate):
    def __init__(self):
        super().__init__('test_publisher', 'test_data', StringDict)
        self.gpsClient = GPSClient()

    def getData(self):
        return self.gpsClient.getLatest()
        # return ["Hello", "World"]

    def createMessage(self, data):
        msg = StringDict()
        # msg.data = f"Time: {data['time']}, Lat: {data['lat']}, Long: {data['long']}, Velocity: {data['vel']}, Track: {data['track']}, Satellite Count: {data['satelliteCount']}, Rel Grade: {data['relGrade']}"
        msg.keys = ["time", "lat", "long", "vel", "track", "satelliteCount", "relGrade"]
        msg.values = [str(data['time']), str(data['lat']), str(data['long']), str(data['vel']), str(data['track']), str(data['satelliteCount']), str(data['relGrade'])]

        return msg

def main(args=None):
    rclpy.init(args=args)
    gpsPublisher = TestPublisher()

    try:
        rclpy.spin(gpsPublisher)
    except KeyboardInterrupt:
        pass
    finally:
        gpsPublisher.gpsClient.signal = False  # Stop the GPS client thread
        gpsPublisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
