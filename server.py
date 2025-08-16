import cv2
import socket
import numpy as np
import struct

# Choose the same port as the client
PORT = 8000

# Create a TCP/IP socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    # Bind the socket to all available interfaces on the chosen port
    server_socket.bind(('', PORT))
    server_socket.listen(1)
    print("Server listening on port", PORT)

    connection, client_address = server_socket.accept()
    print(f"Connection from: {client_address}")

    # Helper variables for receiving data
    payload_size = struct.calcsize("L")
    data = b''

    while True:
        # Receive the size of the incoming message
        while len(data) < payload_size:
            packet = connection.recv(4096)
            if not packet:
                break
            data += packet
        
        if not packet:
            break

        # Extract the message size and the frame data
        packed_msg_size = data[:payload_size]
        data = data[payload_size:]
        msg_size = struct.unpack("L", packed_msg_size)[0]

        # Receive the rest of the frame data
        while len(data) < msg_size:
            data += connection.recv(4096)

        frame_data = data[:msg_size]
        data = data[msg_size:]

        # Decode the frame
        np_frame = np.frombuffer(frame_data, np.uint8)
        frame = cv2.imdecode(np_frame, cv2.IMREAD_COLOR)

        # Your computer vision logic goes here
        # Example: display the frame
        cv2.imshow('Live Stream', frame)

        # Exit the loop on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except (ConnectionRefusedError, BrokenPipeError, ConnectionResetError) as e:
    print(f"Connection error: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
finally:
    # Clean up resources
    print("Releasing resources and closing sockets.")
    if 'connection' in locals():
        connection.close()
    server_socket.close()
    cv2.destroyAllWindows()
