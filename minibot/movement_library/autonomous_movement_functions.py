# from turtle import right
from PID import PID
# from roverLink import roverLink
from pySabertooth import Sabertooth
import time

# def mapDigits(input, inputlower, inputupper, mappedlower, mappedupper):
#     if input < inputlower:
#         input = inputlower
#     elif input > inputupper:
#         input = inputupper
#     scale = (mappedupper - mappedlower) / (inputupper - inputlower)
#     mapped_value = mappedlower + (input - inputlower) * scale

#     return mapped_value

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu

def restrict360(val) -> float:
    """ Output: [0.0, 360.0) """
    return val % 360.0

def restrict180(val) -> float:
    """ Output: [-180.0, 180.0) """
    angle = restrict360(val)
    return angle if angle < 180 else angle - 360

def nearestAngle(curr, target) -> float:
    """ Calculates the shortest signed angle to turn from curr to target, shifts inputs to [0.0, 360.0) if not already. """
    curr = restrict360(curr)
    target = restrict360(target)
    diff = restrict360(target - curr)
    return diff - 360 if diff > 180 else diff

turnMargin = 1 # Degrees

class RoverAutonomous(Node):
    def __init__(self):
        # Initialize the ROS node
        super().__init__('rover_autonomous')

        # Create a SaberTooth client instance for motor control
        self.saberClient = Sabertooth(port='/dev/ttyS0', baudrate=9600)
        self.stop()

        # Variable to hold the current IMU orientation data
        self.imuYaw = None

        # Create a subscription to the /imu/data topic
        self.imu_subscription = self.create_subscription(
            Imu,
            '/Imu',
            self.imu_callback,
            10  # Queue size
        )
        
        # Control code for moving rover
        self.turnPID = PID(kP=0.1, kI=0.01, kD=0.001, outputRange=[-1.0, 1.0], accumLimit=1000.0)
        self.offset = None
        self.currAVel = 0.0
        self.currVel = 0.0

    def imu_callback(self, msg):
        # print(msg)
        # print(self.getYaw())
        self.imuYaw = msg.orientation.z
        if self.offset is None: self.offset = self.imuYaw

    def getYaw(self):
        if self.imuYaw is None: return None
        return self.imuYaw - self.offset

    def getYaw_180(self):
        if self.imuYaw is None: return None
        return restrict180(self.getYaw())

    def getYaw_360(self):
        if self.imuYaw is None: return None
        return restrict360(self.getYaw())

    def validateTargetYaw(self, targetYaw):
        if targetYaw is None: targetYaw = self.getYaw_360()
        return restrict360(targetYaw)
    
    def checkIMU(self, timeout=5):
        """ Wait for IMU data to be received. Default timeout is after 5 seconds. """
        print("CHECKING IMU")
        rclpy.spin_once(self)  # Spin once to update the subscription
        print("IMU subscriber node started")
        start = time.time()
        while self.imuYaw is None and time.time() - start < timeout:
            rclpy.spin_once(self)  # Spin once to update the subscription
            self.get_logger().info("Waiting for IMU data...")
            time.sleep(0.1)        
        if self.imuYaw is not None:
            self.get_logger().info("IMU data received, proceeding with operations.")
            return True
        else:
            self.get_logger().error(f"IMU data not received within {timeout} seconds.")
            return False

    def driveFor(self, sec, drivePower, turnPower=None, targetYaw=None):
        """ Drive for a specified number of seconds at a given power level. """
        if turnPower is None:
            turnPower = drivePower
        targetYaw = self.validateTargetYaw(targetYaw)
        self.get_logger().info(f"driveFor\t(sec={sec:8.3f}, drivePower={drivePower:8.3f}, turnPower={turnPower:8.3f}, targetYaw={targetYaw:8.3f})")
        start = time.time()
        curr = start
        targetYaw = self.validateTargetYaw(targetYaw)
        while curr - start < sec:
           self.drive(drivePower, turnPower, targetYaw)
           time.sleep(0.1)
           curr = time.time()
        self.stop()

    def drive(self, drivePower, turnPower, targetYaw):
        """ Applies power to left/right motor based on power and current heading. """
        rclpy.spin_once(self)
        if self.imuYaw is None:
            self.get_logger().error("IMU data not available, cannot run drive().")
            return False
        if turnPower is None:
            turnPower = drivePower
        targetYaw = self.validateTargetYaw(targetYaw)
        startAngle = self.getYaw()
        turnDegrees = nearestAngle(startAngle, targetYaw) # Function auto restricts to [0.0, 360.0)
        targetAngle = startAngle + turnDegrees
        yawError = turnPower * self.turnPID.calculate(targetAngle, startAngle)

        # Yaw follows right hand rule
        left = drivePower - yawError
        right = drivePower + yawError

        self.get_logger().info(f"Left:{left:8.3f}    Right:{right:8.3f}    Target:{targetYaw:8.3f}    Current:{self.getYaw_360():8.3f}")
        self.driveMotors(left, right)
        return True

    # def drive(self, drivePower, turnPower, targetYaw=None):
    #     """ targetYaw: [0.0, 360.0) """
    #     rclpy.spin_once(self)
    #     if self.imuYaw is None:
    #         self.get_logger().error("IMU data not available, cannot run drive().")
    #         return False
    #     targetYaw = self.validateTargetYaw(targetYaw)
    #     currentYaw = self.getYaw_360()
    #     yawError = turnPower * self.turnPID.calculate(targetYaw, currentYaw)

    #     # Yaw follows right hand rule
    #     left = drivePower - yawError
    #     right = drivePower + yawError

    #     print(f"target: {targetYaw:8.3f}\tcurrent:{self.getYaw_360():8.3f}\terror:{yawError:8.3f}")
    #     self.driveMotors(left, right)
    #     return True

    def calcVel(self) -> float:
        raise NotImplementedError("getVel no yet done")
        

    def turnVel(self, turnPower, targetVel, timeout=10):
        raise NotImplementedError("turnVel not yet done")
        
                
    def turnto(self, turnPower, targetYaw, margin=turnMargin, timeout=10):
        """ Turns the rover to a specific angle [0.0, 360.0) CCW+. """
        self.get_logger().info(f"turnto\t(turnPower={turnPower:8.3f}, targetYaw  ={targetYaw:8.3f}, margin={margin:8.3f}, timeout={timeout:8.3f})")
        if self.checkIMU() == False:
            self.get_logger().error("IMU data not available, cannot run turnto().")
            return False
        
        targetYaw = self.validateTargetYaw(targetYaw)
        startAngle = self.getYaw_360()
        turnDegrees = nearestAngle(startAngle, targetYaw)
        status = self.turnby(turnPower, turnDegrees, margin, timeout)
        self.stop()
        self.get_logger().info(f"Turnto:    Target:{targetYaw:8.3f}    Current:{self.getYaw_360():8.3f}")
        return status

    def turnby(self, turnPower, turnDegrees, margin=turnMargin, timeout=10):
        """ Turns the rover by any degree CCW+."""
        self.get_logger().info(f"turnby\t(turnPower={turnPower:8.3f}, turnDegrees={turnDegrees:8.3f}, margin={margin:8.3f}, timeout={timeout:8.3f})")
        if self.checkIMU() == False:
            self.get_logger().error("IMU data not available, cannot run turnby().")
            return False
        
        start = time.time()
        startAngle = self.getYaw()
        currAngle = startAngle
        targetAngle = startAngle + turnDegrees
        
        while abs(currAngle - targetAngle) > margin and time.time() - start < timeout:
            rclpy.spin_once(self)
            currAngle = self.getYaw()
            if currAngle is None:
                self.get_logger().error("IMU data not available, stopping turnby().")
                break
            power = turnPower * self.turnPID.calculate(targetAngle, currAngle)
            # Yaw follows right hand rule
            left = -power
            right = power
            self.driveMotors(left, right)
            self.get_logger().info(f"Left:{left:8.3f}    Right:{right:8.3f}    Target:{targetAngle:8.3f}    Current:{currAngle:8.3f}    YawError:{power/turnPower:8.3f}    IntegralAccum:{self.turnPID.getIntegralAccum()}")
            time.sleep(0.1)  # Add a small delay to avoid overwhelming the CPU
        
        self.stop()
        if abs(currAngle - targetAngle) <= margin:
            self.get_logger().info("turnby: completed successfully.")
            return True
        else:
            self.get_logger().error(f"turnby: failed to reach target within {timeout} seconds.")
            return False

    def stop(self):
        self.driveMotors(0, 0)

    def driveMotors(self, powerL, powerR):
        self.leftMotor(powerL)
        self.rightMotor(powerR)

    def leftMotor(self, power):
        # self.saberClient.drive(2, -power)
        pass

    def rightMotor(self, power):
        # self.saberClient.drive(1, -power)
        pass

# Initialize ROS 2 and run the node
def main(args=None):
    rclpy.init(args=args)
    rover = RoverAutonomous()
    # Default test set to False
    reset = False
    test1 = False
    test2 = False
    test3 = False

    # Uncomment tests to True as needed
    # reset = True
    # test1 = True
    # test2 = True
    # test3 = True
    print(reset, test1, test2, test3)
    try:
        # Wait for IMU data to be received
        if rover.checkIMU(10) == False:
            rover.get_logger().error("IMU data not available, exiting.")
            raise RuntimeError("IMU data not available.")
        if reset:
            print("RESET")
            #rover.turnto(40, -10, 3, 15)
            pass
        if test1:
            print("TEST 1")
            # Test new imuServer class with accel
            rover.turnto(40, 45)
            time.sleep(1)
            rover.turnto(40, -45)
            time.sleep(1)
            rover.turnto(40, 0)
            time.sleep(1)
            pass
        if test2:
            print("TEST 2")
            # Testing driving forward and turning
            rover.driveFor(sec=2, drivePower=25, turnPower=10, targetYaw=0)
            time.sleep(2)
            rover.turnto(turnPower=40, targetYaw=180, margin=5, timeout=10)
            time.sleep(2)
            rover.driveFor(sec=2, drivePower=25, turnPower=10)
            time.sleep(2)
            # Testing turning while driving
            rover.driveFor(sec=2, drivePower=25, turnPower=20, targetYaw=135)
            time.sleep(2)
            # Testing driving backward and turning
            rover.driveFor(sec=2, drivePower=-25, turnPower=20, targetYaw=180)
            time.sleep(2)
            # Returning to approximate start
            rover.turnto(turnPower=40, targetYaw=0, margin=5, timeout=10)
        if test3:
            print("TEST 3")
            rover.turnto(40, 5)
            time.sleep(1)
            rover.turnto(40, -5)
            time.sleep(1)
            rover.turnto(40, 0)
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        rover.get_logger().error(f"An error occurred: {e}")
    finally:
        rover.stop()
        rover.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

