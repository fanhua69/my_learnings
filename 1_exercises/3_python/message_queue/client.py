import zmq
import time

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5555")

for request_nbr in range(5):
    print(f"Sending request {request_nbr}...")
    socket.send_string("Hello") 
    message = socket.recv_string()
    print(f"Received request: {message}")
    time.sleep(1)

    