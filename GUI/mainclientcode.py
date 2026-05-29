import socket
import json
from logitechController import Logitech

controllerclient = Logitech()

try:
    s = socket.socket (socket.AF_INET, socket.SOCK_STREAM)
    s.connect(("localhost", 8080))
    while True:
        #msg = s.recv(1024)
        s.send(bytes(json.dumps(controllerclient.getLatestInputs()), encoding = "utf-8"))
        #print(msg.decode("utf-8"))

finally:
    s.close()