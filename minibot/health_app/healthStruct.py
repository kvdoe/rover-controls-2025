from dataclasses import dataclass
from typing import List

@dataclass
class Location:
    Latitude: float
    Longitude: float
    Velocity: float
    Track: float
    constellationSize: int

@dataclass
class BodyCamera:
    CameraID: str
    Status: float

@dataclass
class Battery:
    Voltage: float
    Percentage: float

@dataclass
class DriveMotor:
    MotorId: str
    Angle: int
    Power: int

@dataclass
class Accessory:
    AccessoryName: str
    Motors: List[DriveMotor] 
    Cameras: List[BodyCamera] 


@dataclass
class HealthLogEntry:
    DateTime: float #Datetime
    Location: Location
    BodyCameras: List[BodyCamera]
    Battery: Battery
    DriveMotors: List[DriveMotor]
    Accessories: List[Accessory]

### REFERENCE ####
'''
{
  "DateTime": DateTime
  "Location": {
    "Latitude": float
    "Longitude": float
    "Velocity": float(m/s)
    "Track": float(rads)
    "constellationSize": int
  }
  "BodyCameras": {
    {
      "CameraID": string,
      "Status": double
    },
    {
      "CameraID": string,
      "Status": double
    },
    
  }
  "Battery": {
    "Voltage": float(V)
    "Percentage": float(V)
  }
  "DriveMotors": {
    {
      "MotorId": string(LeftDriveMotor),
      "Angle": int or None,
      "Power": int,
      
    },
    {
      "MotorId": string(RightDriveMotor),
      "Angle": intorNone,
      "Power": int,
      
    }
  }
  #Ichangedthistobeindividualpublishersandsubscriberstomodularizethingsand
  "Accessories": {
    "AccessoryName": string(arm,
    drill),
    "Motors": {
      {
        "MotorId": string,
        "Angle": intorNone,
        "Power": int,
        
      },
      {
        "MotorId": string,
        "Angle": intorNone,
        "Power": int,
        
      },
      Cameras": {  {  "CameraID": string,  "Status": double  },  }  }
'''