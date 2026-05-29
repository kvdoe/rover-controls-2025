import cv2

cap = cv2.VideoCapture('/dev/video0') # Check if your camera is /dev/video0
if not cap.isOpened():
    print("Error: Unable to open the camera")
    exit(1)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Unable to read from the camera")
        break

    cv2.imshow("Camera Stream", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

