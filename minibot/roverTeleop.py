from turtle import right
from roverLink import roverLink
from movement_library.pySabertooth import Sabertooth
import time
import traceback

# def mapDigits(input, inputlower, inputupper, mappedlower, mappedupper):
#     if input < inputlower:
#         input = inputlower
#     elif input > inputupper:
#         input = inputupper
#     scale = (mappedupper - mappedlower) / (inputupper - inputlower)
#     mapped_value = mappedlower + (input - inputlower) * scale
    
#     return mapped_value

class RoverTeleop():
    def __init__(self):
        self.roverLinkClient=roverLink()
        self.saberClient=Sabertooth(port='/dev/ttyS0',baudrate=9600)
        self.leftMotor(0)
        self.rightMotor(0)

    def startServer(self):
        self.roverLinkClient.start()

    def startTeleop(self):
        while not self.roverLinkClient.isClientRunning():
            time.sleep(1)
        try:
            while True:
                power=self.roverLinkClient.getLatestControllerCommand()
                print(power["axis"][1], power["axis"][3])
                self.leftMotor(speed=-100*power["axis"][3])
                self.rightMotor(speed=-100*power["axis"][1])
        except Exception as e:
            print("Exception occurred")
            print(e)
            self.leftMotor(0)
            self.rightMotor(0)


    def getLatestControllerCommand(self):
        return self.roverLinkClient.getLatestControllerCommand()
    
    def leftMotor(self,speed):
        self.saberClient.drive(1, speed)

    def rightMotor(self,speed):
        self.saberClient.drive(2, speed)

if __name__ == "__main__":
    rover=RoverTeleop()
    rover.startServer()
    rover.startTeleop()
