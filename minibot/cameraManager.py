import cv2
import cv2.aruco as aruco
import numpy as np
import time

cam = cv2.VideoCapture(0)  # the path depends on your specific system 0 for tx2 1 for nano
dictionary = aruco.Dictionary_get(aruco.DICT_4X4_50)
parameters = aruco.DetectorParameters_create()

while True:
    check, frame = cam.read()
    corners, ids, rejected_img_points = aruco.detectMarkers(frame, dictionary, parameters=parameters)

    if np.all(ids is not None):  # If there are markers found by detector
        for i in range(0, len(ids)):  # Iterate in markers
            print("id: ", ids[i])
            # estimate camera pose using SolvePnP
            aruco.drawDetectedMarkers(frame, corners)  # Draw A square around the markers
            # cv2.drawFrameAxes(frame, ..., ..., ..., ...) requires calibration

    cv2.imshow('/dev/video1', frame)
    key = cv2.waitKey(1)
    if key == 27:
        break

cam.release()
cv2.destroyAllWindows()

# calibrate camera
# estimate depth and orientation using aruco markers
# Download opencv-python version 4.6.0.66 since we'll be using that


# class cameraManager():
#     def __init__(self) -> None:
#         pass

#     def video_capture(self, cam, dictionary, parameters):

#         while True:
#             check, frame = cam.read()
#             corners, ids, rejected_img_points = aruco.detectMarkers(frame, dictionary, parameters=parameters)

#             if np.all(ids is not None):  # If there are markers found by detector
#                 for i in range(0, len(ids)):  # Iterate in markers
#                     print("id: ", ids[i])
#                     # estimate camera pose using SolvePnP
#                     aruco.drawDetectedMarkers(frame, corners)  # Draw A square around the markers
#                     # cv2.drawFrameAxes(frame, ..., ..., ..., ...) requires calibration

#             cv2.imshow('/dev/video0', frame)



# if __name__ == '__main__':
#     cam = cv2.VideoCapture(1)
#     dictionary = aruco.Dictionary_get(aruco.DICT_4X4_50)
#     parameters = aruco.DetectorParameters_create()
#     camera = cameraManager()

#     try:
#         camera.video_capture(cam=cam, dictionary=dictionary, parameters=parameters)
#     except KeyboardInterrupt:
#         # Kill thread
#         key = cv2.waitKey(1)
#         if key == 27:
#             cam.release()
#             cv2.destroyAllWindows()