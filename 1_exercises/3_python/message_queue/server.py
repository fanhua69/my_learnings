import zmq
import time

ctx = zmq.Context()
socket = ctx.socket(zmq.REP)

socket.bind("tcp://*:5555")

print("Server is ready to receive messages...")


while True:
    message = socket.recv_string()
    print(f"Received request: {message}")

    time.sleep(1)

    socket.send_string("world")

    