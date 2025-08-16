import cv2
import socket
import numpy as np
import struct
import time

# Replace with your server's IP address and a chosen port
SERVER_IP = '192.168.1.45'
PORT = 8000

# Initialize the webcam
# The index might be different. 0 is the common default for USB cameras.
# You can use `ls /dev/video*` on the Raspberry Pi to check device numbers.
cap = cv2.VideoCapture(0)

# Check if the camera opened successfully
if not cap.isOpened():
    print("Error: Could not open video device.")
    exit()

# Set a lower resolution to reduce network load
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Create a TCP/IP socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    print(f"Connecting to server at {SERVER_IP}:{PORT}...")
    client_socket.connect((SERVER_IP, PORT))
    print("Connection successful.")

    # Define an encoding parameter for JPEG quality (0-100)
    # A lower value reduces bandwidth but may decrease quality.
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 90]

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Encode the frame as a JPEG image
        _, encoded_frame = cv2.imencode('.jpg', frame, encode_param)
        data = encoded_frame.tobytes()

        # Pack the size of the frame data and then the frame data itself
        message_size = struct.pack("L", len(data))
        
        # Send the message size and then the frame data
        client_socket.sendall(message_size + data)

        # Optional: Add a small delay to control the frame rate
        time.sleep(0.01)

except (ConnectionRefusedError, BrokenPipeError, ConnectionResetError) as e:
    print(f"Connection error: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
finally:
    # Clean up resources
    print("Releasing resources and closing socket.")
    cap.release()
    client_socket.close()
