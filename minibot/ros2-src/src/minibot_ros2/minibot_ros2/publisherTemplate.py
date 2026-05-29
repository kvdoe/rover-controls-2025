from rclpy.node import Node
from std_msgs.msg import String
from abc import ABC, abstractmethod

class PublisherTemplate(Node, ABC):
    def __init__(self, nodeName, topicName, msgType=String, timerPeriod=0.5):
        super().__init__(nodeName)
        self.publisher = self.create_publisher(msgType, topicName, 10)
        self.timerPeriod = timerPeriod
        self.timer = self.create_timer(self.timerPeriod, self.publishData)
        self.get_logger().info(f'{nodeName} Node Initialized')

    @abstractmethod
    def getData(self):
        pass

    @abstractmethod
    def createMessage(self, data):
        pass

    def publishData(self):
        data = self.getData()
        if data:
            msg = self.createMessage(data)
            self.publisher.publish(msg)
            # self.get_logger().info(f'Publishing: {msg.data}')