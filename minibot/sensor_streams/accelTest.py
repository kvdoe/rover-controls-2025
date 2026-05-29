import threading
import smbus
import time
import math
# Assuming Kalman.py containing KalmanAngle class exists in the same directory
# from Kalman import KalmanAngle
# Placeholder KalmanAngle class if Kalman.py is not available
class KalmanAngle:
    def __init__(self):
        self.Q_angle = 0.001   # Process noise variance for the accelerometer
        self.Q_bias = 0.003    # Process noise variance for the gyro bias
        self.R_measure = 0.03  # Measurement noise variance - this is actually the variance of the measurement noise

        self.angle = 0.0  # Reset the angle
        self.bias = 0.0   # Reset bias

        self.P = [[0.0, 0.0], [0.0, 0.0]] # Error covariance matrix

    def getAngle(self, newAngle, newRate, dt):
        # Step 1: Predict state
        rate = newRate - self.bias
        self.angle += dt * rate

        # Step 2: Predict error covariance
        self.P[0][0] += dt * (dt*self.P[1][1] - self.P[0][1] - self.P[1][0] + self.Q_angle)
        self.P[0][1] -= dt * self.P[1][1]
        self.P[1][0] -= dt * self.P[1][1]
        self.P[1][1] += self.Q_bias * dt

        # Step 3: Calculate Kalman gain
        S = self.P[0][0] + self.R_measure # Estimate error
        K = [self.P[0][0] / S, self.P[1][0] / S] # Kalman gain

        # Step 4: Update estimate with measurement
        y = newAngle - self.angle # Angle difference
        self.angle += K[0] * y
        self.bias += K[1] * y

        # Step 5: Update error covariance
        P00_temp = self.P[0][0]
        P01_temp = self.P[0][1]

        self.P[0][0] -= K[0] * P00_temp
        self.P[0][1] -= K[0] * P01_temp
        self.P[1][0] -= K[1] * P00_temp
        self.P[1][1] -= K[1] * P01_temp

        return self.angle

    def setAngle(self, angle):
        self.angle = angle

# --- Constants ---
# MPU6050 Registers
PWR_MGMT_1   = 0x6B
SMPLRT_DIV   = 0x19
CONFIG       = 0x1A
GYRO_CONFIG  = 0x1B
ACCEL_CONFIG = 0x1C
INT_ENABLE   = 0x38
ACCEL_XOUT_H = 0x3B
ACCEL_YOUT_H = 0x3D
ACCEL_ZOUT_H = 0x3F
GYRO_XOUT_H  = 0x43
GYRO_YOUT_H  = 0x45
GYRO_ZOUT_H  = 0x47

# Conversion Constants
# Assuming default ±2g range for accelerometer
ACCEL_SENSITIVITY_2G = 16384.0  # LSB/g
# Assuming ±2000 dps range for gyroscope (set via GYRO_CONFIG = 24)
GYRO_SENSITIVITY_2000DPS = 16.4 # LSB/(deg/s)
G_IN_INCHES_PER_SEC_SQ = 386.0886 # Conversion factor from g to in/s^2
RAD_TO_DEG = 57.2957786

# --- Helper Functions ---
def restrict360(val):
    """ Restricts angle to [0.0, 360.0) """
    return val % 360.0

def restrict180(val):
    """ Restricts angle to [-180.0, 180.0) """
    angle = restrict360(val)
    return angle if angle < 180 else angle - 360

# --- IMU Server Class ---
class IMUServer(threading.Thread):
    """
    A Threaded class to handle reading and processing MPU6050 IMU data.
    Provides methods to get filtered angles and converted acceleration.
    """
    def __init__(self, bus_number=1, device_address=0x68, restrict_pitch=False):
        """
        Initializes the IMU server thread.

        Args:
            bus_number (int): The I2C bus number (1 for most Raspberry Pi).
            device_address (int): The I2C address of the MPU6050.
            restrict_pitch (bool): Use alternative roll/pitch calculation (see AN3461).
        """
        threading.Thread.__init__(self)
        self.daemon = True  # Allow main program to exit even if this thread is running

        # I2C Communication setup
        self.bus_number = bus_number
        self.DeviceAddress = device_address
        self.bus = None # Initialized in run()

        # Sensor Configuration & Sensitivity
        self.restrict_pitch = restrict_pitch
        self.accel_sensitivity = ACCEL_SENSITIVITY_2G
        self.gyro_sensitivity = GYRO_SENSITIVITY_2000DPS

        # Kalman Filters
        self.kalmanX = KalmanAngle()
        self.kalmanY = KalmanAngle()
        self.kalmanZ = KalmanAngle() # Note: Yaw estimation relies purely on gyro integration

        # State Variables - Angles (degrees)
        self.kalAngleX = 0.0
        self.kalAngleY = 0.0
        self.kalAngleZ = 0.0 # Yaw estimate (will drift)

        # State Variables - Offsets (degrees)
        self.initialOffsetGX = None
        self.initialOffsetGY = None
        self.initialOffsetGZ = None

        # State Variables - Accelerometer
        self.accX_raw = 0
        self.accY_raw = 0
        self.accZ_raw = 0
        self.accX_ips2 = 0.0 # inches/s^2
        self.accY_ips2 = 0.0
        self.accZ_ips2 = 0.0

        # Timing
        self.timer = time.time()

        print("IMUServer initialized. Starting thread...")
        self.start() # Start the thread execution

    # --- Public Getters ---
    def getLatest(self):
        """
        Returns the latest processed sensor data.

        Returns:
            tuple: (gyroX_rel, gyroY_rel, gyroZ_rel, accX_ips2, accY_ips2, accZ_ips2)
                   Angles are relative to the initial orientation (degrees).
                   Acceleration is in inches/s^2.
                   Returns zeros if offsets haven't been captured yet.
        """
        if self.initialOffsetGX is not None:
            return (
                self.getLocalGX(), self.getLocalGY(), self.getLocalGZ(),
                self.getAccX_ips2(), self.getAccY_ips2(), self.getAccZ_ips2(),
            )
        else:
            # Return zeros before initialization/offset capture is complete
            return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    # Absolute angles (raw Kalman filter output)
    def getGXAbs(self): return self.kalAngleX
    def getGYAbs(self): return self.kalAngleY
    def getGZAbs(self): return self.kalAngleZ # Sign convention might need adjustment

    # Local angles (relative to initial startup orientation)
    def getLocalGX(self): return self.getGXAbs() - self.initialOffsetGX if self.initialOffsetGX is not None else 0.0
    def getLocalGY(self): return self.getGYAbs() - self.initialOffsetGY if self.initialOffsetGY is not None else 0.0
    def getLocalGZ(self): return self.getGZAbs() - self.initialOffsetGZ if self.initialOffsetGZ is not None else 0.0

    # Local angles restricted to [-180, 180)
    def getX_180(self): return restrict180(self.getLocalGX())
    def getY_180(self): return restrict180(self.getLocalGY())
    def getZ_180(self): return restrict180(self.getLocalGZ())

    # Local angles restricted to [0, 360)
    def getX_360(self): return restrict360(self.getLocalGX())
    def getY_360(self): return restrict360(self.getLocalGY())
    def getZ_360(self): return restrict360(self.getLocalGZ())

    # Accelerometer getters
    def getAccXRaw(self): return self.accX_raw
    def getAccYRaw(self): return self.accY_raw
    def getAccZRaw(self): return self.accZ_raw
    def getAccX_ips2(self): return self.accX_ips2
    def getAccY_ips2(self): return self.accY_ips2
    def getAccZ_ips2(self): return self.accZ_ips2

    def isReady(self):
        """ Checks if the initial offsets have been captured. """
        return self.initialOffsetGX is not None

    # --- Private Helper Methods ---
    def _setup_bus(self):
        """ Initializes the smbus connection. """
        try:
            self.bus = smbus.SMBus(self.bus_number)
            # Perform a dummy read to check connection
            self.bus.read_byte_data(self.DeviceAddress, PWR_MGMT_1)
            print(f"I2C Bus {self.bus_number} connected successfully to address 0x{self.DeviceAddress:X}.")
            return True
        except Exception as e:
            print(f"Error connecting to I2C bus {self.bus_number} at address 0x{self.DeviceAddress:X}: {e}")
            self.bus = None
            return False

    def _MPU_Init(self):
        """ Initializes the MPU6050 sensor settings. """
        if not self.bus:
            print("Error: I2C Bus not available for MPU Init.")
            return False
        try:
            # Wake up MPU6050
            self.bus.write_byte_data(self.DeviceAddress, PWR_MGMT_1, 0x00)
            time.sleep(0.1)
            # Set clock source to PLL with X gyro reference (recommended)
            self.bus.write_byte_data(self.DeviceAddress, PWR_MGMT_1, 0x01)
            time.sleep(0.1)

            # Set sample rate divider: Sample Rate = Gyro Rate / (1 + SMPLRT_DIV)
            # Gyro Rate is 8kHz when DLPF enabled. 8000 / (1 + 7) = 1kHz sample rate.
            self.bus.write_byte_data(self.DeviceAddress, SMPLRT_DIV, 7)

            # Configure Digital Low Pass Filter (DLPF) for Accel/Gyro
            # Value 6 = Accel BW 5Hz, Gyro BW 5Hz (Max filtering)
            self.bus.write_byte_data(self.DeviceAddress, CONFIG, 6)

            # Configure Gyroscope Scale Range (±2000 dps)
            # 24 = 0b00011000 => FS_SEL = 3 => ±2000 dps
            self.bus.write_byte_data(self.DeviceAddress, GYRO_CONFIG, 24)

            # Configure Accelerometer Scale Range (Default is ±2g)
            # AFS_SEL=0 (0x00) => ±2g (No change needed for default)
            # self.bus.write_byte_data(self.DeviceAddress, ACCEL_CONFIG, 0) # Uncomment if needed
            # IMPORTANT: Ensure self.accel_sensitivity matches the range set here.

            # Enable Data Ready Interrupt (optional but good practice)
            self.bus.write_byte_data(self.DeviceAddress, INT_ENABLE, 1)

            print("MPU6050 Initialized (Accel Range: +/- 2g Default, Gyro Range: +/- 2000dps)")
            return True
        except Exception as e:
            print(f"Error initializing MPU6050: {e}")
            return False

    def _read_raw_data(self, addr):
        """ Reads two bytes from the specified address (high byte first). """
        try:
            high = self.bus.read_byte_data(self.DeviceAddress, addr)
            low = self.bus.read_byte_data(self.DeviceAddress, addr + 1)
            value = (high << 8) | low

            # Convert to signed value
            if value > 32768:
                value -= 65536
            return value
        except Exception as e:
            # print(f"Warning: Failed to read raw data from address 0x{addr:X}: {e}") # Too verbose
            raise # Re-raise the exception to be caught by the main loop's error handler

    def _calculate_angles_from_accel(self, accX, accY, accZ):
        """ Calculates roll and pitch from accelerometer readings. """
        # Avoid division by zero and sqrt of negative by using small epsilons if needed
        # Check for zero magnitude components carefully if sensor can be perfectly level
        accZ_safe = accZ if accZ != 0 else 1e-6
        acc_mag_xy = math.sqrt(accX**2 + accZ_safe**2)
        acc_mag_yz = math.sqrt(accY**2 + accZ_safe**2)

        if self.restrict_pitch:
            # Roll calculation sensitive around Y-axis, Pitch around X-axis
            roll = math.atan2(accY, accZ_safe) * RAD_TO_DEG
            pitch = math.atan(-accX / (acc_mag_yz if acc_mag_yz != 0 else 1e-6)) * RAD_TO_DEG
        else:
            # Roll calculation sensitive around X-axis, Pitch around Y-axis (more common)
            roll = math.atan(accY / (acc_mag_xy if acc_mag_xy != 0 else 1e-6)) * RAD_TO_DEG
            pitch = math.atan2(-accX, accZ_safe) * RAD_TO_DEG
        return roll, pitch

    def _update_kalman_filters(self, roll, pitch, gyroXRate, gyroYRate, gyroZRate, dt):
        """ Updates the Kalman filters for X, Y, and Z axes. """
        # --- Roll (X axis) Update ---
        # Reset filter if angle flips past vertical quickly
        if (roll < -90 and self.kalAngleX > 90) or (roll > 90 and self.kalAngleX < -90):
            self.kalmanX.setAngle(roll)
            self.kalAngleX = roll
        else:
            self.kalAngleX = self.kalmanX.getAngle(roll, gyroXRate, dt)

        # --- Pitch (Y axis) Update ---
        # Adjust gyro rate sign if rolled past +/- 90 degrees
        if abs(self.kalAngleX) > 90:
            gyroYRate = -gyroYRate
        # Reset filter if angle flips past vertical quickly
        if (pitch < -90 and self.kalAngleY > 90) or (pitch > 90 and self.kalAngleY < -90):
            self.kalmanY.setAngle(pitch)
            self.kalAngleY = pitch
        else:
            self.kalAngleY = self.kalmanY.getAngle(pitch, gyroYRate, dt)

        # --- Yaw (Z axis) Update ---
        # Yaw relies solely on gyro integration, Kalman filter just smooths it.
        # Does NOT correct drift without a magnetometer.
        integratedGyroZ = self.kalAngleZ + gyroZRate * dt
        self.kalAngleZ = self.kalmanZ.getAngle(integratedGyroZ, gyroZRate, dt) # Filter the integrated value

    def _capture_initial_offsets(self):
        """ Captures the initial orientation as offsets if not already done. """
        if self.initialOffsetGX is None:
            self.initialOffsetGX = self.kalAngleX
            self.initialOffsetGY = self.kalAngleY
            self.initialOffsetGZ = self.kalAngleZ
            print("IMU initial offsets captured.")

    # --- Main Execution Loop ---
    def run(self):
        """ The main loop executed by the thread. """
        if not self._setup_bus():
            return # Stop thread if bus setup fails

        if not self._MPU_Init():
            print("Halting thread due to MPU initialization failure.")
            if self.bus: self.bus.close()
            return

        # Short pause for sensor stabilization after init
        time.sleep(0.5)

        # --- Initial Read for Kalman Setup ---
        try:
            accX_init = self._read_raw_data(ACCEL_XOUT_H)
            accY_init = self._read_raw_data(ACCEL_YOUT_H)
            accZ_init = self._read_raw_data(ACCEL_ZOUT_H)
            roll_init, pitch_init = self._calculate_angles_from_accel(accX_init, accY_init, accZ_init)

            self.kalmanX.setAngle(roll_init)
            self.kalmanY.setAngle(pitch_init)
            self.kalmanZ.setAngle(0) # Initialize yaw Kalman to 0

            # Set initial angles based on first reading
            self.kalAngleX = roll_init
            self.kalAngleY = pitch_init
            self.kalAngleZ = 0.0

            print("Kalman filters initialized with initial accelerometer readings.")
        except Exception as e:
            print(f"Error during initial IMU read for Kalman setup: {e}")
            if self.bus: self.bus.close()
            return # Stop thread if initial read fails

        self.timer = time.time() # Reset timer after setup
        error_count = 0
        max_errors = 50 # Threshold before attempting re-init

        # --- Main Loop ---
        while True:
            current_time = time.time()
            dt = current_time - self.timer
            # Avoid issues with dt being zero or negative after error/sleep
            if dt <= 0:
                time.sleep(0.001)
                continue
            self.timer = current_time

            try:
                # 1. Read Raw Sensor Data
                self.accX_raw = self._read_raw_data(ACCEL_XOUT_H)
                self.accY_raw = self._read_raw_data(ACCEL_YOUT_H)
                self.accZ_raw = self._read_raw_data(ACCEL_ZOUT_H)
                gyroX_raw = self._read_raw_data(GYRO_XOUT_H)
                gyroY_raw = self._read_raw_data(GYRO_YOUT_H)
                gyroZ_raw = self._read_raw_data(GYRO_ZOUT_H)

                # 2. Convert Raw Data to Physical Units
                self.accX_ips2 = (self.accX_raw / self.accel_sensitivity) * G_IN_INCHES_PER_SEC_SQ
                self.accY_ips2 = (self.accY_raw / self.accel_sensitivity) * G_IN_INCHES_PER_SEC_SQ
                self.accZ_ips2 = (self.accZ_raw / self.accel_sensitivity) * G_IN_INCHES_PER_SEC_SQ
                gyroXRate = gyroX_raw / self.gyro_sensitivity # deg/s
                gyroYRate = gyroY_raw / self.gyro_sensitivity # deg/s
                gyroZRate = gyroZ_raw / self.gyro_sensitivity # deg/s

                # 3. Calculate Roll/Pitch from Accelerometer (for filter correction)
                roll_acc, pitch_acc = self._calculate_angles_from_accel(self.accX_raw, self.accY_raw, self.accZ_raw)

                # 4. Update Kalman Filters
                self._update_kalman_filters(roll_acc, pitch_acc, gyroXRate, gyroYRate, gyroZRate, dt)

                # 5. Capture Initial Offsets (if not already done)
                # Done after first successful filter update
                self._capture_initial_offsets()

                error_count = 0 # Reset error count on successful iteration

            except KeyboardInterrupt:
                print("KeyboardInterrupt received in IMU thread. Stopping.")
                break # Exit the while loop
            except Exception as e: # Catch potential IOErrors from _read_raw_data or other issues
                error_count += 1
                print(f"Error in IMU loop (Count: {error_count}): {e}")
                if error_count > max_errors:
                    print("Maximum error threshold reached. Attempting re-initialization...")
                    # Attempt re-init (bus setup might be needed too if connection lost)
                    if self.bus: # Try to close existing bus if it exists
                       try: self.bus.close()
                       except: pass
                    if self._setup_bus(): # Try to re-establish bus connection
                        if self._MPU_Init():
                           print("MPU Re-initialized successfully.")
                           error_count = 0 # Reset errors after successful re-init
                           self.timer = time.time() # Reset timer
                           # Consider resetting Kalman filters and offsets if needed
                           # self.initialOffsetGX = None
                           continue # Continue to next loop iteration
                        else:
                           print("MPU Re-initialization failed.")
                    else:
                        print("Bus reconnection failed during re-initialization attempt.")
                    # If re-init fails, wait longer before trying again or break
                    print("Waiting before next attempt...")
                    time.sleep(2.0)
                else:
                    time.sleep(0.1) # Short delay after a minor error

            # Loop Delay - Ensure a minimum loop time if desired,
            # but dt calculation handles variable loop times for filters.
            time.sleep(0.005) # Small delay to prevent tight-looping on errors or very fast execution

        # --- Cleanup ---
        print("IMU Server thread run() method finished.")
        if self.bus:
            try:
                # Optional: Set MPU back to sleep?
                # self.bus.write_byte_data(self.DeviceAddress, PWR_MGMT_1, 0x40)
                self.bus.close()
                print("I2C Bus closed.")
            except Exception as e:
                print(f"Error closing I2C bus: {e}")

# --- Main Execution ---
if __name__ == "__main__":
    print("Starting MPU6050 Test Program...")
    imu = None
    try:
        # Instantiate the IMU server thread
        imu = IMUServer(bus_number=1) # Adjust bus_number if needed

        # Wait for the IMU to be ready (initial offsets captured)
        print("Waiting for IMU to initialize and capture offsets...")
        while not imu.isReady():
            if not imu.is_alive():
                raise RuntimeError("IMU thread failed to initialize.")
            time.sleep(0.5)
        print("IMU Ready. Starting data loop.")

        # Main loop to read and print data
        while True:
            if not imu.is_alive():
                 print("Error: IMU thread is no longer running.")
                 break

            # Get the latest combined data
            gx, gy, gz, ax_ips2, ay_ips2, az_ips2 = imu.getLatest()

            # Print formatted data
            print(f"Angles(rel deg): X={gx: >8.2f}, Y={gy: >8.2f}, Z={gz: >8.2f} | "
                  f"Accel(in/s²): X={ax_ips2: >9.2f}, Y={ay_ips2: >9.2f}, Z={az_ips2: >9.2f}")

            # Control loop frequency
            time.sleep(0.1) # Print data ~10 times per second

    except KeyboardInterrupt:
        print("\nKeyboardInterrupt received. Exiting program.")
    except RuntimeError as e:
        print(f"Runtime Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred in the main block: {e}")
    finally:
        # The IMUServer thread is a daemon, so it should exit automatically
        # when the main thread finishes. No explicit stop needed unless
        # cleanup within the thread itself is critical upon KeyboardInterrupt.
        print("Main program finished.")
