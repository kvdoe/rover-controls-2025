#Connections
#MPU6050 - Raspberry pi
#VCC - 5V  (2 or 4 Board)
#GND - GND (6 - Board)
#SCL - SCL (5 - Board)
#SDA - SDA (3 - Board)

import threading
from Kalman import KalmanAngle
import smbus
import time
import math

def restrict360(val):
    """ Output: [0.0, 360.0) """
    return val % 360.0

def restrict180(val):
    """ Output: [-180.0, 180.0) """
    angle = restrict360(val)
    return angle if angle < 180 else angle - 360

class imuServer(threading.Thread):
    def __init__(self):
        threading.Thread.__init__(self)
        self.kalAngleX = None
        self.kalAngleY = None
        self.kalAngleZ = None
        self.initialOffsetGX = None
        self.initialOffsetGY = None
        self.initialOffsetGZ = None
        self.accX = None
        self.accY = None
        self.accZ = None
        self.start()

    def getLatest(self):
        if (self.initialOffsetGX is not None and
            self.initialOffsetGY is not None and
            self.initialOffsetGZ is not None):
            return (
                self.getLocalGX(),
                self.getLocalGY(),
                self.getLocalGZ(),
                self.getLocalAX(),
                self.getLocalAY(),
                self.getLocalAZ(),
            )
        else: return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    # Absolute are the actual values reported by the imu before any kind of setups like "zeroing"
    def getGXAbs(self): return self.kalAngleX if self.kalAngleX is not None else 0.0
    def getGYAbs(self): return self.kalAngleY if self.kalAngleY is not None else 0.0
    def getGZAbs(self): return -self.kalAngleZ if self.kalAngleZ is not None else 0.0

    # Unlimited degrees, robot-relative
    def getLocalGX(self):
        """ Unlimited degrees """
        if (self.initialOffsetGX is not None): return self.getGXAbs() - self.initialOffsetGX
        else: return 0.0

    def getLocalGY(self):
        """ Unlimited degrees """
        if (self.initialOffsetGY is not None): return self.getGYAbs() - self.initialOffsetGY
        else: return 0.0

    def getLocalGZ(self):
        """ Unlimited degrees """
        if (self.initialOffsetGZ is not None): return -(self.getGZAbs() - self.initialOffsetGZ)
        else: return 0.0

    def getLocalAX(self):
        if (self.accX is not None): return self.accX
        else: return 0.0

    def getLocalAY(self):
        if (self.accY is not None): return self.accY
        else: return 0.0
    
    def getLocalAZ(self):
        if (self.accZ is not None): return self.accZ
        else: return 0.0
    
    # Robot-relative, restricted to [-180.0, 180.0): includes -180, excludes 180 (i.e. 180 turns to -180, 180.1 turns to -179.9, 179.9 stays as 179.9)
    def getX_180(self):
        """ Output: [-180.0, 180.0) """
        return restrict180(self.getLocalGX())

    def getY_180(self):
        """ Output: [-180.0, 180.0) """
        return restrict180(self.getLocalGY())

    def getZ_180(self):
        
        """ Output: [-180.0, 180.0) """
        return restrict180(self.getLocalGZ())

    # Robot-relative, Restricted to [0.0, 360.0): includes 0, excludes 360 (i.e. 360 turns to 0, 360.1 turns to 0.1, 359.9 stays as 359.9)
    def getX_360(self):
        """ Output: [0.0, 360.0) """
        return restrict360(self.getLocalGX())

    def getY_360(self):
        """ Output: [0.0, 360.0) """
        return restrict360(self.getLocalGY())

    def getZ_360(self):
        """ Output: [0.0, 360.0) """
        return restrict360(self.getLocalGZ())

    # def signum(num):
    #     return math.copysign(1.0, num)

    # Actual imu reading loop
    def run(self):
        kalmanX = KalmanAngle()
        kalmanY = KalmanAngle()
        kalmanZ = KalmanAngle()

        RestrictPitch = False   #Comment out to restrict roll to ±90deg instead - please read: http://www.freescale.com/files/sensors/doc/app_note/AN3461.pdf
        radToDeg = 57.2957786
        #some MPU6050 Registers and their Address
        PWR_MGMT_1   = 0x6B
        SMPLRT_DIV   = 0x19
        CONFIG       = 0x1A
        GYRO_CONFIG  = 0x1B
        INT_ENABLE   = 0x38
        ACCEL_XOUT_H = 0x3B
        ACCEL_YOUT_H = 0x3D
        ACCEL_ZOUT_H = 0x3F
        GYRO_XOUT_H  = 0x43
        GYRO_YOUT_H  = 0x45
        GYRO_ZOUT_H  = 0x47


        #Read the gyro and acceleromater values from MPU6050
        def MPU_Init():
            #write to sample rate register
            bus.write_byte_data(DeviceAddress, SMPLRT_DIV, 7)

            #Write to power management register
            bus.write_byte_data(DeviceAddress, PWR_MGMT_1, 1)

            #Write to Configuration register
            #Setting DLPF (last three bit of 0X1A to 6 i.e '110' It removes the noise due to vibration.) https://ulrichbuschbaum.wordpress.com/2015/01/18/using-the-mpu6050s-dlpf/
            bus.write_byte_data(DeviceAddress, CONFIG, int('0000110',2))

            #Write to Gyro configuration register
            bus.write_byte_data(DeviceAddress, GYRO_CONFIG, 24) # Setting to 24 which is ±2000 dps

            #Write to interrupt enable register
            bus.write_byte_data(DeviceAddress, INT_ENABLE, 1)


        def read_raw_data(addr):
            #Accelero and Gyro value are 16-bit
            high = bus.read_byte_data(DeviceAddress, addr)
            low = bus.read_byte_data(DeviceAddress, addr+1)

            #concatenate higher and lower value
            value = ((high << 8) | low)

            #to get signed value from mpu6050
            if(value > 32768):
                    value = value - 65536
            return value

        bus = smbus.SMBus(1)    # or bus = smbus.SMBus(0) for older version boards
        DeviceAddress = 0x68   # MPU6050 device address

        MPU_Init()

        time.sleep(1)
        #Read Accelerometer raw value
        accX = read_raw_data(ACCEL_XOUT_H)
        accY = read_raw_data(ACCEL_YOUT_H)
        accZ = read_raw_data(ACCEL_ZOUT_H)

        if (RestrictPitch):
            roll = math.atan2(accY,accZ) * radToDeg
            pitch = math.atan(-accX/math.sqrt((accY**2)+(accZ**2))) * radToDeg
        else:
            roll = math.atan(accY/math.sqrt((accX**2)+(accZ**2))) * radToDeg
            pitch = math.atan2(-accX,accZ) * radToDeg
        kalmanX.setAngle(roll)
        kalmanY.setAngle(pitch)
        gyroXAngle = roll
        gyroYAngle = pitch
        gyroZAngle = 0  # Initialize yaw angle
        compAngleX = roll
        compAngleY = pitch
        compAngleZ = 0

        timer = time.time()
        time.sleep(.1)
        flag = 0
        while True:
            if(flag >100): #Problem with the connection
                print("There is a problem with the connection. Reconnecting ...")
                MPU_Init()
                flag=0
                continue
            try:
                #Read Accelerometer raw value
                self.accX = accX = read_raw_data(ACCEL_XOUT_H)
                self.accY = accY = read_raw_data(ACCEL_YOUT_H)
                self.accZ = accZ = read_raw_data(ACCEL_ZOUT_H)

                #Read Gyroscope raw value
                gyroX = read_raw_data(GYRO_XOUT_H)
                gyroY = read_raw_data(GYRO_YOUT_H)
                gyroZ = read_raw_data(GYRO_ZOUT_H)

                dt = time.time() - timer
                timer = time.time()

                if (RestrictPitch):
                    roll = math.atan2(accY,accZ) * radToDeg
                    pitch = math.atan(-accX/math.sqrt((accY**2)+(accZ**2))) * radToDeg
                else:
                    roll = math.atan(accY/math.sqrt((accX**2)+(accZ**2))) * radToDeg
                    pitch = math.atan2(-accX,accZ) * radToDeg

                # Correct gyroscope scaling for ±2000 dps
                gyroXRate = gyroX/16.4
                gyroYRate = gyroY/16.4
                gyroZRate = gyroZ/16.4

                if ((roll < -90 and self.kalAngleX > 90) or (roll > 90 and self.kalAngleX < -90)):
                    kalmanX.setAngle(roll)
                    compAngleX = roll
                    self.kalAngleX = roll
                    gyroXAngle = roll
                else:
                    self.kalAngleX = kalmanX.getAngle(roll, gyroXRate, dt)

                if (abs(self.kalAngleX) > 90):
                    gyroYRate = -gyroYRate
                    self.kalAngleY = kalmanY.getAngle(pitch, gyroYRate, dt)
                else:
                    if ((pitch < -90 and self.kalAngleY > 90) or (pitch > 90 and self.kalAngleY < -90)):
                        kalmanY.setAngle(pitch)
                        compAngleY = pitch
                        self.kalAngleY = pitch
                        gyroYAngle = pitch
                    else:
                        self.kalAngleY = kalmanY.getAngle(pitch, gyroYRate, dt)

                # Yaw estimation based on gyroscope integration (will drift over time)
                gyroZAngle += gyroZRate * dt
                self.kalAngleZ = kalmanZ.getAngle(gyroZAngle, gyroZRate, dt) # Using gyro integration for yaw

                # Zero all values
                if (self.initialOffsetGX is None):
                    self.initialOffsetGX = self.kalAngleX
                if (self.initialOffsetGY is None):
                    self.initialOffsetGY = self.kalAngleY
                if (self.initialOffsetGZ is None):
                    self.initialOffsetGZ = self.kalAngleZ

                #angle = (rate of change of angle) * change in time
                gyroXAngle += gyroXRate * dt
                gyroYAngle += gyroYRate * dt

                #compAngle = constant * (old_compAngle + angle_obtained_from_gyro) + constant * angle_obtained from accelerometer
                compAngleX = 0.93 * (compAngleX + gyroXRate * dt) + 0.07 * roll
                compAngleY = 0.93 * (compAngleY + gyroYRate * dt) + 0.07 * pitch
                compAngleZ += gyroZRate * dt # Simple integration for complementary filter on yaw

                if ((gyroXAngle < -180) or (gyroXAngle > 180)):
                    gyroXAngle = self.kalAngleX
                if ((gyroYAngle < -180) or (gyroYAngle > 180)):
                    gyroYAngle = self.kalAngleY
                if ((gyroZAngle < -180) or (gyroZAngle > 180)):
                    gyroZAngle = self.kalAngleZ

                # print("Raw Gyro Z: %9.4f" % gyroZRate) # Added raw gyro Z rate
                # print("Integrated Gyro Z: %9.4f" % gyroZAngle) # Added integrated gyro Z angle
                # print("Kalman Z: %9.4f" % self.kalAngleZ) # Added Kalman filtered Z angle
                # print("Offset Z: %9.4f" % self.initialOffsetGZ) # Added offset Z

                # print("Angle X: %4.4f" %(self.kalAngleX - self.initialOffsetGX))
                # print("tAngle Y: %4.4f" %float(str(self.kalAngleY)))
                #print(str(roll)+"  "+str(gyroXAngle)+"  "+str(compAngleX)+"  "+str(self.kalAngleX)+"  "+str(pitch)+"  "+str(gyroYAngle)+"  "+str(compAngleY)+"  "+str(kalAngleY))
                time.sleep(0.005)
            except KeyboardInterrupt as exc:
                print("Stopping IMU server")
                return
            except Exception as exc:
                flag += 1

if __name__ == "__main__":
    imu = imuServer()
    while True:
        print("Angle X:     %9.4f" % imu.getLocalGX() +
            "\tAngle Y:     %9.4f" % imu.getLocalGY() +
            "\tAngle Z:     %9.4f" % imu.getLocalGZ())

        print("Angle X 180: %9.4f" % imu.getX_180() +
            "\tAngle Y 180: %9.4f" % imu.getY_180() +
            "\tAngle Z 180: %9.4f" % imu.getZ_180())

        print("Angle X 360: %9.4f" % imu.getX_360() +
            "\tAngle Y 360: %9.4f" % imu.getY_360() +
            "\tAngle Z 360: %9.4f" % imu.getZ_360())

        # print(imu.getLatest())
        time.sleep(0.005)
    
    while False:
#        print("Angle X:     %9.4f" % imu.getLocalGX() +
#            "\tAngle Y:     %9.4f" % imu.getLocalGY() +
#            "\tAngle Z:     %9.4f" % imu.getLocalGZ())

        print(imu.getLatest())
        time.sleep(0.005)
