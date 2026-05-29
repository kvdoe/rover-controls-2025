# from gpsClient import GPSClient
import numpy as np
import math
import sys

# class AutoRover():
#     def move():
#         pass

print('------1')
import pyzed.sl as sl
print('------2')
# Initialize ZED camera
# zed = sl.Camera()
# init_params = sl.InitParameters()
# status = zed.open(init_params)

# # Capture image and retrieve point cloud
# runtime_parameters = sl.RuntimeParameters()
# point_cloud = sl.Mat()

# if zed.grab(runtime_parameters) == sl.ERROR_CODE.SUCCESS:
#     zed.retrieve_measure(point_cloud, sl.MEASURE.XYZRGBA, sl.MEM.CPU)
## Color Object and Distance Detection
## By Oscar Alvarez
## mathoscaralvarez@gmail.com

import cv2
import numpy as np


## Declaring Global Variables
color_thresh = 50
b = r = g = xpos = ypos = 0
clicked = False

## Color selection function for cv2 to get x, y
## coordinates of mouse by double clicking
def get_color_func(event, x, y, flags, param):
  if event == cv2.EVENT_LBUTTONDBLCLK:
    global b, g, r, xpos, ypos, clicked
    clicked = True
    xpos = x
    ypos = y
    b, g, r = zed_frame[y, x]
    b = int(b)
    g = int(g)
    r = int(r)

# Select which camera, 0, 1, 2, etc. to capture from
zed_cap = cv2.VideoCapture(1)

# Set resolution of video capture
zed_res = [1280,720] # Resolution [x,y]
zed_cap.set(3, zed_res[0] * 2) # * 2 b/c ZED Camera puts two images next to each other
zed_cap.set(4, zed_res[1])


# Get frame of video as a picture 
ret, zed_frame = zed_cap.read()

# Left ZED video camera and Right ZED video camera
lzed = zed_frame[ 0:zed_res[0], 0:zed_res[1] ] # Left Camera
rzed = zed_frame[ zed_res[0]:2*zed_res[0], 0:zed_res[1] ] # Right Camera
color_frame = zed_frame

while True:
  ret, zed_frame = zed_cap.read()
  
  # Left ZED video camera and Right ZED video camera
  lzed = zed_frame[ 0:zed_res[0], 0:zed_res[1] ] # Left Camera
  rzed = zed_frame[ zed_res[0]:2*zed_res[0], 0:zed_res[1] ] # Right Camera
  
  # Named the window, will use this name for changing settings
  cv2.namedWindow('ZED Camera', cv2.WINDOW_NORMAL) 
  cv2.imshow('ZED Camera', zed_frame)
  
  ## Get color using the get_color_func that was made
  cv2.setMouseCallback('ZED Camera', get_color_func)

  if clicked:
    low_color = np.array([b-color_thresh, g-color_thresh, r-color_thresh])
    high_color = np.array([b+color_thresh, g+color_thresh, r+color_thresh])
    color_mask = cv2.inRange(zed_frame, low_color, high_color)
    # Show or send frame(s)
    color_frame = cv2.bitwise_and(zed_frame, zed_frame, mask=color_mask)
    cv2.namedWindow('Color Mask', cv2.WINDOW_NORMAL) 
    cv2.imshow('Color Mask', color_frame)

  key = cv2.waitKey(1) & 0xFF
  if key == ord('q'):
    break

cv2.destroyAllWindows()

