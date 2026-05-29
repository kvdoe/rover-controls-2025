from tkinter import *
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import cv2
from PIL import Image, ImageTk
import time
import random 


root = tb.Window(themename="darkly")
root.title("Maverick Rover Team")
root.iconbitmap(r'C:\Users\HugoF\Downloads\RoverTeam.ico')
root.geometry('1600x1300')

my_notebook = tb.Notebook(root, bootstyle="dark")
my_notebook.pack(pady=20)

# Create frames for each tab
tab0 = tb.Frame(my_notebook)
tab1 = tb.Frame(my_notebook)
tab2 = tb.Frame(my_notebook)
tab3 = tb.Frame(my_notebook)
tab4 = tb.Frame(my_notebook)

# Add frames to notebook (tabs)
my_notebook.add(tab0, text="Home")
my_notebook.add(tab1, text="Teleop Control")
my_notebook.add(tab2, text="Arm Controls")
my_notebook.add(tab3, text="Autonomous")
my_notebook.add(tab4, text="Health logs")

# Creating button frame to hold buttons
button_frame = tb.Frame(tab0)
button_frame.pack(pady=10)

# Setup for video display in tab0
video_label1 = Label(tab0)
video_label1.pack(pady=200)

# Initialize the video capture to None (no camera initially active)
cap = None
is_streaming = False  # Flag to control video streaming

# Function to stop video stream
def stop_video():
    global is_streaming, cap
    is_streaming = False  # Set the streaming flag to False
    if cap and cap.isOpened():  # If a camera is active and opened, release it
        cap.release()
        cap = None
    video_label1.configure(image="")  # Clear the video label display

# Function to start video stream on the selected camera
def VideoStream(camera_index):
    global cap, is_streaming
    stop_video()  # Stop any previous streams before switching

    # Small delay to ensure the camera is fully released
    time.sleep(0.6)
    
    cap = cv2.VideoCapture(camera_index)  # Open the specified camera (0 = front, 1 = back, etc.)
    is_streaming = True  # Set streaming flag to True

    def update_video():
        if is_streaming:
            ret, frame = cap.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)
                video_label1.imgtk = imgtk
                video_label1.configure(image=imgtk)
            video_label1.after(10, update_video)

    update_video()  # Start updating the video

# Left camera button (front camera)
leftCamButton = tb.Button(button_frame, text="Left Camera", bootstyle="info", command=lambda: VideoStream(0))
leftCamButton.pack(side=LEFT, padx=10)

# Right camera button (back camera)
rightCamButton = tb.Button(button_frame, text="Right Camera", bootstyle="info", command=lambda: VideoStream(1))
rightCamButton.pack(side=LEFT, padx=10)

# Arm camera button currently out of range since no other cameras are in my computer.
armCamButton = tb.Button(button_frame, text="Arm Camera", bootstyle="info", command=lambda: VideoStream(2))
armCamButton.pack(side=LEFT, padx=10)

connectToRover = tb.Button(text="Connect to Rover", bootstyle="info")
connectToRover.pack(padx=10)

# Progress bar setup
progress_bar = tb.Progressbar(root, bootstyle="danger", length=200, mode="determinate")
progress_bar.pack(pady=50)
progress_bar["value"] = 50

# Progress bar text
progress_text = Label(root, text="Signal Strength: 50%", font=("Helvetica", 14), bg="black", fg="white")
progress_text.pack()

# Function to update progress and text
def update_progress(value):
    progress_bar["value"] = value
    progress_text.config(text=f"Signal Strength: {value}%")

# Update the progress bar after 2 seconds
root.after(2000, lambda: update_progress(75))







# Function to toggle button state
toggle_state = False  # Variable to track the toggle state

def toggle_signal():
    global toggle_state
    toggle_state = not toggle_state  # Toggle the state
    if toggle_state:
        toggle_button.config(text="Battery On", bootstyle="success")  # Change button appearance for 'On' state
    else:
        toggle_button.config(text="Battery Off", bootstyle="danger")  # Change button appearance for 'Off' state

# Add a round toggle button under the signal strength display
toggle_button = tb.Button(root, text="Battery Off", bootstyle="danger", command=toggle_signal)
toggle_button.pack(pady=20)











# Additional content on other tabs
teleop_label = tb.Label(tab1, text="Teleoperation Control Panel", font=("Helvetica", 18), bootstyle="info")
teleop_label.pack(pady=10)
teleop_button = tb.Button(tab1, text="Start Teleop", bootstyle="success")
teleop_button.pack(pady=10)

arm_label = tb.Label(tab2, text="Arm Controls Panel", font=("Helvetica", 18), bootstyle="info")
arm_label.pack(pady=20)
arm_button = tb.Button(tab2, text="Activate Arm", bootstyle="warning")
arm_button.pack(pady=10)

auto_label = tb.Label(tab3, text="Autonomous Control Panel", font=("Helvetica", 18), bootstyle="info")
auto_label.pack(pady=20)
auto_button = tb.Button(tab3, text="Start Autonomous Mode", bootstyle="danger")
auto_button.pack(pady=10)

health_label = tb.Label(tab4, text="Rover Health Logs", font=("Helvetica", 18), bootstyle="info")
health_label.pack(pady=20)
health_button = tb.Button(tab4, text="View Logs", bootstyle="primary")
health_button.pack(pady=10)

# Start main loop
root.mainloop()

# Release the video capture and destroy windows after GUI is closed
if cap:
    cap.release()
cv2.destroyAllWindows()
