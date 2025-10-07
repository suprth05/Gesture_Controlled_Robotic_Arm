import cv2
import pyfirmata2
from cvzone.HandTrackingModule import HandDetector
import time

# Set up the Arduino and Servo pins
comport = '/dev/ttyUSB0'  # Change this to your Arduino port
board = pyfirmata2.Arduino(comport)

# Pins for the servos
servo_pins = [board.get_pin('d:9:s'), board.get_pin('d:10:s'), board.get_pin('d:11:s'), board.get_pin('d:12:s'), board.get_pin('d:13:s')]

# Initialize hand detector
detector = HandDetector(detectionCon=0.8, maxHands=1)

# Start video capture from webcam
video = cv2.VideoCapture(0)

# Initialize servo angles
servo_angles = [0, 0, 0, 0, 0]  # Initial angle for each servo

# Function to update servo angles gradually
def update_servo_angle(servo_index, target_angle):
    # Gradually move the servo to the target angle
    current_angle = servo_angles[servo_index]
    if current_angle < target_angle:
        servo_angles[servo_index] += 1
    elif current_angle > target_angle:
        servo_angles[servo_index] -= 1
    # Send the updated angle to the servo
    servo_pins[servo_index].write(servo_angles[servo_index])
    
def decrement_servo_angle(servo_index, target_angle):
    # Gradually move the servo to the target angle
    current_angle = servo_angles[servo_index]
    if current_angle > target_angle:
        servo_angles[servo_index] -= 1
    elif current_angle < target_angle:
        servo_angles[servo_index] += 1
    # Send the updated angle to the servo
    servo_pins[servo_index].write(servo_angles[servo_index])

while True:
    ret, frame = video.read()
    if not ret:
        print("Failed to grab frame. Exiting...")
        break

    frame = cv2.flip(frame, 1)  # Flip the frame for mirror effect

    # Detect hands
    hands, img = detector.findHands(frame)
    if hands:
        lmList = hands[0]
        fingerUp = detector.fingersUp(lmList)

        print(fingerUp)  # Print the finger states (optional for debugging)

        # Map fingers to servos and control the servo movement
        if fingerUp[4]==0:
            for i in range(5):
                if fingerUp[i] == 1:  # If the finger is up
                    if servo_angles[i] < 180:  # Ensure the angle doesn't exceed 180 degrees
                        update_servo_angle(i, 180)  # Move servo to 180 degrees
        if fingerUp[4]==1:
            for i in range(5):
                if fingerUp[i] == 1:  # If the finger is up
                    if servo_angles[i] > 0:  # Ensure the angle doesn't exceed 180 degrees
                        decrement_servo_angle(i, 0)
                        
        

    # Show the video feed
    cv2.imshow("Hand Gesture Servo Control", frame)

    # Break loop if 'k' key is pressed
    if cv2.waitKey(1) & 0xFF == ord("k"):
        break

# Release video capture and close windows
video.release()
cv2.destroyAllWindows()
