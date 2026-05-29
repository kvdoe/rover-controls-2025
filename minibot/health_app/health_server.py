import socket
import threading
import json
from typing import List
from healthStruct import Location, Battery, BodyCamera, DriveMotor, Accessory
import time


class HealthLogUpdater:
    def __init__(self):
        self._location = Location(0.0, 0.0, 0.0, 0.0, 0)
        self._battery = Battery(0.0, 0.0)
        self._body_cameras: List[BodyCamera] = []
        self._drive_motors: List[DriveMotor] = []
        self._accessories: List[Accessory] = []
        self._lock = threading.Lock()

    def update_location(self, latitude, longitude, velocity, track, constellation_size):
        with self._lock:
            self._location = Location(latitude, longitude, velocity, track, constellation_size)

    def update_battery(self, voltage, percentage):
        with self._lock:
            self._battery = Battery(voltage, percentage)

    def update_body_camera(self, camera_id, status):
        with self._lock:
            existing_camera = next((cam for cam in self._body_cameras if cam.CameraID == camera_id), None)
            if existing_camera:
                existing_camera.Status = status
            else:
                self._body_cameras.append(BodyCamera(CameraID=camera_id, Status=status))

    def update_drive_motor(self, motor_id, angle, power):
        with self._lock:
            existing_motor = next((motor for motor in self._drive_motors if motor.MotorId == motor_id), None)
            if existing_motor:
                existing_motor.Angle = angle
                existing_motor.Power = power
            else:
                self._drive_motors.append(DriveMotor(MotorId=motor_id, Angle=angle, Power=power))

    def update_accessory(self, accessory_name, motors, cameras):
        with self._lock:
            existing_accessory = next((acc for acc in self._accessories if acc.AccessoryName == accessory_name), None)
            if existing_accessory:
                # Update existing accessory's motors and cameras
                existing_accessory.Motors = [motor.__dict__ for motor in motors]
                existing_accessory.Cameras = [camera.__dict__ for camera in cameras]
            else:
                # Add new accessory
                self._accessories.append(Accessory(
                    AccessoryName=accessory_name,
                    Motors=[motor.__dict__ for motor in motors],
                    Cameras=[camera.__dict__ for camera in cameras]
                ))

    def get_health_log(self):
        with self._lock:
            return {
                "Location": self._location.__dict__,
                "Battery": self._battery.__dict__,
                "BodyCameras": [cam.__dict__ for cam in self._body_cameras],
                "DriveMotors": [motor.__dict__ for motor in self._drive_motors],
                "Accessories": [acc.__dict__ for acc in self._accessories]
            }

    # def send_log(self, host='10.42.0.1', port=6969):
    #     log = self.get_health_log()
    #     log_json = json.dumps(log, indent=2)

    #     try:
    #         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    #             sock.connect((host, port))
    #             sock.sendall(log_json.encode('utf-8'))
    #             print(f"Health log successfully sent to {host}:{port}.")
    #     except ConnectionError as e:
    #         print(f"Failed to send health log: {e}")

    def start_server(self, host='0.0.0.0', port=6969):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.bind((host, port))
            server_socket.listen(1)
            print(f"Server listening on {host}:{port}")

            while True:
                client_socket, client_address = server_socket.accept()
                print(f"Connection from {client_address}")
                with client_socket:
                    while True:
                        log = self.get_health_log()
                        log_json = json.dumps(log, indent=2)
                        try:
                            client_socket.sendall(log_json.encode('utf-8'))
                            time.sleep(1)
                        except ConnectionError:
                            print(f"Connection lost with {client_address}")
                            break

    def start_background_server(self):
        thread = threading.Thread(target=self.start_server, daemon=True)
        thread.start()

if __name__ == "__main__":
    updater = HealthLogUpdater()
    updater.update_location(32.7767, -96.7970, 15.0, 0.5, 10)
    updater.update_battery(12.5, 90.0)
    updater.update_body_camera("Cam001", 1.0)
    updater.update_drive_motor("Motor001", 45, 80)
    updater.update_accessory("Arm", 
                             motors=[DriveMotor("ArmMotor001", 90, 100)], 
                             cameras=[BodyCamera("CamArm001", 1.0)])

    # Start the server
    updater.start_server()
