import streamlit as st
import cv2
import pyfirmata2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
import time

# Set up the Arduino and Servo pins
comport = '/dev/ttyUSB0'  # Change this to your Arduino port
board = pyfirmata2.Arduino(comport)

# Pins for the servos
servo_pins = [
    board.get_pin('d:9:s'),
    board.get_pin('d:10:s'),
    board.get_pin('d:11:s'),
    board.get_pin('d:12:s'),
    board.get_pin('d:13:s')
]

# Initialize hand detector
detector = HandDetector(detectionCon=0.8, maxHands=1)

# Start video capture from webcam
video = cv2.VideoCapture(0)

# Initialize servo angles
servo_angles = [0, 0, 0, 0, 0]  # Initial angles

# Function to update servo angles
def update_servo_angle(servo_index, target_angle):
    current_angle = servo_angles[servo_index]
    if current_angle < target_angle:
        servo_angles[servo_index] += 1
    elif current_angle > target_angle:
        servo_angles[servo_index] -= 1
    servo_pins[servo_index].write(servo_angles[servo_index])

def decrement_servo_angle(servo_index, target_angle):
    current_angle = servo_angles[servo_index]
    if current_angle > target_angle:
        servo_angles[servo_index] -= 1
    elif current_angle < target_angle:
        servo_angles[servo_index] += 1
    servo_pins[servo_index].write(servo_angles[servo_index])

# Streamlit UI
st.title("Gesture-Controlled Robotic Arm 🤖✋")
st.write("Control the robotic arm using hand gestures.")

# Button to start/stop video feed
start_video = st.button("Start Video")
stop_video = st.button("Stop Video")

# Placeholder for video stream
video_placeholder = st.empty()

# Stream video only when start button is pressed
if start_video:
    while True:
        ret, frame = video.read()
        if not ret:
            st.error("Failed to grab frame.")
            break

        frame = cv2.flip(frame, 1)

        # Detect hands
        hands, img = detector.findHands(frame)
        if hands:
            lmList = hands[0]
            fingerUp = detector.fingersUp(lmList)

            # Move servos based on detected gestures
            if fingerUp[4] == 0:  # If thumb is down, move servos up
                for i in range(5):
                    if fingerUp[i] == 1 and servo_angles[i] < 180:
                        update_servo_angle(i, 180)
            if fingerUp[4] == 1:  # If thumb is up, move servos down
                for i in range(5):
                    if fingerUp[i] == 1 and servo_angles[i] > 0:
                        decrement_servo_angle(i, 0)

        # Convert frame to RGB for Streamlit
        imgRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Display the video feed in Streamlit
        video_placeholder.image(imgRGB, channels="RGB", use_column_width=True)

        # Add slight delay for smoother processing
        time.sleep(0.03)

        # Stop the loop if the user presses the stop button
        if stop_video:
            break

# Release resources after stopping video
video.release()

