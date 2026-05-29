# IMPORT LIST
import gps
import math
import sys
import time
import zulu
import threading

EARTHRADIUS = 6371.1
TTL = 10
MAX_CACHE_SIZE = 10000

class GPSClient(threading.Thread):
    def __init__(self, interpolation=False):
        """
        ### Retrieve real-time gps information
        Such information includes: latitude, longitude, track,
        grade, velocity, compass headings.

        ### Arguments:
            interpolation (False): Whether to interpolate data or not.
        """
        threading.Thread.__init__(self)
        self.session = gps.gps(mode=gps.WATCH_ENABLE)
        # self.currentValue = None

        # most recent gps information
        self.liveLat: float = None
        self.liveLong: float = None
        self.liveTrack: float = None
        # self.liveHeading = None
        self.liveRelGrade: float = None
        self.liveVelocity: float = None
        # self.compass = None
        self.liveTime = None
        self.liveAltitude: float = None
        self.liveSatelliteCount: int = None

        # for interpolation calculations
        self.prevVelocity: float = None
        self.prevLat: float = None
        self.prevLong: float = None
        self.prevTrack: float = None
        self.prevTime = None
        self.prevAltitude: float = None

        # utility values
        self.epsilon = 1e-6 # for division by zero checking

        self.gpsCache = {}

        # kill loop signal
        self.signal = True

        # interpolate or not
        self.interpolate = interpolation
        # look up table consisting of gps and interpolated coordinates
        self.lookUp = {}

        # Start thread
        self.start()

    def getLatest(self) -> dict:
        """
        ## Warning!
        If robot is on an incline but moving without changes in altitude, 
        grade will be 0 (i.e. flat ground).
        ### Returns:
            #### A dictionary containing:
            - lat: latitude
            - long: longitude
            - time: current time
            - track: track ?
            - vel: velocity ?
            - relGrade: change in altitude from previous check
            - satCount: number of satellites in view
        """
        # return self.currentValue
        return {'time': self.liveTime,
                'lat': self.liveLat,
                'long': self.liveLong,
                'vel': self.liveVelocity,
                'track': self.liveTrack,
                # 'heading': self.liveHeading, # use track
                'relGrade': self.liveRelGrade,
                'satCount': self.liveSatelliteCount
        }

    def getPosition(self) -> dict:
        return {'lat': self.liveLat,
                'long': self.liveLong
        }

    def getTrack(self) -> float:
        return self.liveTrack

    def getRelGrade(self) -> float:
        """
        Returns the relative grade (Not absolute grade) of the robot.
        Updated based on only changes in height and position.
        """
        return self.liveRelGrade

    def getVelocity(self) -> float:
        return self.liveVelocity
    
    def __checkValidity(self):
        """
        Check previous and live values of atltitude, latitude, and longitude.
        """
        if(self.prevAltitude != None and self.liveAltitude != None
           and self.prevLat != None and self.liveLat != None
           and self.prevLong != None and self.liveLong !=  None):
            return True
        return False

    def __calculateTrack(self):
        """
        Calculates angle of travel, returns a +/- radians
        """
        if(abs(self.liveLat - self.prevLat) > self.epsilon): # prevent division by zero
            return math.atan2(self.liveLat - self.prevLat, self.liveLong - self.prevLong)
        return self.liveTrack
    
    def __calculateDeltaAlt(self):
        """
        Calculates change in altitude, returns a +/- value
        """
        result = 0.0
        if(self.liveAltitude != self.prevAltitude):
            result = self.liveAltitude - self.prevAltitude
            self.prevAltitude = self.liveAltitude
        return result
    
    def __calculateDistance(self):
        """
        Distance traveled with Pythagorean Theorem
        """
        a = self.liveLat - self.prevLat
        b = self.liveLong - self.prevLong
        c = math.sqrt(pow(a, 2.0) + pow(b, 2.0))
        return c
    def __calculateRelativeGrade(self):

        """
        Calculates relative grade by dividing change in altitude (+ or -) over change in position (+),
        returns grade in non-percent form.
        ## Warning!
        Use with caution! If robot is on an incline but moving without changes in altitude, 
        this method will return grade of 0 (i.e. flat ground).
        #### Example: 
        - 1.0 delta lat (rise) / 1.0 delta long (run) = grade of 1.0, angle in degrees is 45.0
        """
        deltaAlt = self.__calculateDeltaAlt()
        deltaPos = self.__calculateDistance()
        if(deltaPos > self.epsilon): # prevent division by zero
            return deltaAlt / deltaPos

    def run(self):
        # print('Starting GPS')
        try:
            # Kill signal
            while self.signal:
                # print('Running GPS') 

                # Get GPS data
                # time.sleep(0.5)
                nextGps = self.session.next()
                print(nextGps)

                if not nextGps:
                    continue

                next = dict(nextGps)

                # Format data
                if next['class'] == 'TPV':
                    # update previous point
                    self.prevAltitude = self.liveAltitude
                    self.prevLat = self.liveLat
                    self.prevLong = self.liveLong
                    # update current point 
                    '''
                    # 3/12/25 Correction by Jason
                    # running into issues on line 121 because you are attempting to subtract 2 strings
                    self.liveLat = getattr(next, 'lat', 'N/A')
                    self.liveLong = getattr(next, 'lon', 'N/A')
                    self.liveTime = getattr(next, 'time', 'N/A')
                    self.liveVelocity = getattr(next, 'speed', 'N/A')
                    self.liveAltitude = getattr(next, 'alt', 'N/A')'
                    '''
                    self.liveLat = next['lat']
                    self.liveLong = next['lon']
                    self.liveTime = next['time']
                    self.liveVelocity = next['speed']
                    self.liveTrack = next['track']
                    #self.liveAltitude = next['alt']

                    if(self.__checkValidity()):
                        self.liveTrack = self.__calculateTrack()
                        self.liveRelGrade = self.__calculateRelativeGrade()

                    # calculate heading - DEPRECEATED 10/4/23. Just use Track, not Heading
                    # self.liveHeading = None if self.liveVelocity < 0.2 else self.calculateHeading()
                if next['class'] == 'SKY':
                    self.liveSatelliteCount = len(getattr(next, 'satellites', 'N/A'))
        except StopIteration:
            pass

        self.session.close()
        # print(f'GPS Session Over')

if __name__ == '__main__':
    # todo remove example call
    # how to call
    gpsp = GPSClient()

    try:
        while 1:
            # In the main thread, print the current value
            print(gpsp.getLatest())
            time.sleep(0.1)
    except KeyboardInterrupt:
        # Kill thread
        gpsp.signal = False
