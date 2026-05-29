import socket
import json
import threading
 
class JSONServer:
    def __init__(self, host='localhost', port=8080):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        self.is_running = True
        print(f"Server started on {self.host}:{self.port}")
 
    def handle_client(self, client_socket):
        try:
            while self.is_running:
                data = client_socket.recv(1024)
                if not data:
                    break
                try:
                    json_data = json.loads(data.decode('utf-8'))
                    print(f"Received JSON: {json_data}")
                except json.JSONDecodeError as e:
                    print(f"Error decoding JSON: {e}")
        finally:
            client_socket.close()
            print("Client disconnected")
 
    def start(self):
        print("Waiting for connections...")
        try:
            while self.is_running:
                client_socket, addr = self.server_socket.accept()
                print(f"Connection from {addr}")
                client_thread = threading.Thread(target=self.handle_client, args=(client_socket,))
                client_thread.start()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            self.is_running = False
            self.server_socket.close()
            print("Server shut down")
 
 
if __name__ == "__main__":
    server = JSONServer(host='0.0.0.0', port=8080)
    server.start()
 