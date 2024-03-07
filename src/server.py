import socket

HOST = "141.51.131.147"  # Standard loop-back interface address (localhost)
PORT = 65432  # Port to listen on (non-privileged ports are > 1023)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    print(f"Running...")
    s.bind((HOST, PORT))
    s.listen()
    conn, addr = s.accept()
    with conn:
        print(f"Connected by {addr}")
        while True:
            try:
                data = conn.recv(1024)
                if not data:
                    break
                print(f"Received {data.decode()}")
                conn.sendall(data)
            except ConnectionResetError:
                print("Connection reset!")
                break
        conn.close()
