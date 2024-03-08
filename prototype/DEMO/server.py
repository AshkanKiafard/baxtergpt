#!/usr/bin/python3

import os
import socket
# import tuck_arms

HOST = "141.51.131.144"  # Standard loopback interface address (localhost)
PORT = 65432  # Port to listen on (non-privileged ports are > 1023)

def server():
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
		s.bind((HOST, PORT))
		s.listen()
		conn, addr = s.accept()
		with conn:
			#print(f"Connected by {addr}")
			while True:
				data = conn.recv(1024)
				print(data)

				if data == "happy":
					os.system("gnome-terminal -e 'bash -c \"baxter; rosrun baxter_tools tuck_arms.py -u\"'")
				else:
					os.system("gnome-terminal -e 'bash -c \"baxter; rosrun baxter_tools tuck_arms.py -t\"'")

				if not data:
					break

				conn.sendall(data)

if __name__ == "__main__":
	os.system("gnome-terminal -e 'bash -c \"baxter;roscore; bash\"'")
	server()