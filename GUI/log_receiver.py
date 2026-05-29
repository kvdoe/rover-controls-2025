import socket
import json

def receive_health_log(host='10.42.0.1', port=6969):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.connect((host, port))
            print(f"Connected to server at {host}:{port}")
            
            while True:
                data = client_socket.recv(4096)
                if not data:
                    print("Connection closed by server.")
                    break
                
                try:
                    log = json.loads(data.decode('utf-8'))
                    print("Received Health Log:")
                    print(json.dumps(log, indent=2))
                except json.JSONDecodeError as e:
                    print(f"Error decoding JSON: {e}")
    except ConnectionError as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    receive_health_log()