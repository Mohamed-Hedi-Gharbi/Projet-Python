import socket

def scan_port(host, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    result = sock.connect_ex((host, port))
    sock.close()
    return result == 0 

if __name__ == "__main__":
    host = "127.0.0.1"
    for port in range(1, 65536):
        if scan_port(host, port):
            print(f"Port {port} is open")