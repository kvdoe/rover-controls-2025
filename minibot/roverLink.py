from operator import is_
import socket
import json
import threading
 
class ClientInfo:
    def __init__(self, address, client_socket):
        self.address = address
        self.client_socket = client_socket

    def __del__(self):
        self.client_socket.close()
        print("Client changed")

class roverLink:
    def __init__(self, host='0.0.0.0', port=8080):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        self.clientInfo = None
        self.is_running = True
        
        self.lock= threading.Lock()
        self.received={"leftPower":0, "rightPower":0} # Initiated with blank axis controller command
        print(f"Server started on {self.host}:{self.port}")
 
    def handle_client(self, client_socket):
        try:
            buffer = ""
            while self.is_running:
                data = client_socket.recv(1024).decode('utf-8')
                if not data:
                    break
                buffer += data
                try:
                    while buffer:
                        buffer = buffer.strip()
                        obj, idx = json.JSONDecoder().raw_decode(buffer)
                        with self.lock:
                            self.received = obj
                        buffer = buffer[idx:]
                except json.JSONDecodeError:
                    continue
        finally:
            client_socket.close()
            self.received={"leftPower":0, "rightPower":0}
            print("Client disconnected")

 
    def backgroundServerService(self):
        print("Waiting for connections...")
        try:
            while self.is_running:
                client_socket, addr = self.server_socket.accept()
                self.clientInfo = ClientInfo(addr, client_socket)
                print(f"Connection from {addr}")
                client_thread = threading.Thread(target=self.handle_client, args=(client_socket,))
                client_thread.start()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            self.is_running = False
            self.server_socket.close()
            print("Server shut down")

    def start(self):
        # Start the server in a separate thread
        server_thread = threading.Thread(target=self.backgroundServerService)
        server_thread.start()

    def getLatestControllerCommand(self):
        return self.received
    
    def isClientRunning(self):
        return self.clientInfo
 
 
if __name__ == "__main__":
    server = roverLink(host='0.0.0.0', port=8080)
    server.start()
 