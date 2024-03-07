# echo-server.py

import socket
import os
# import tuck_arms 
os.system("gnome-terminal")
HOST = "141.51.131.144"  # Standard loopback interface address (localhost)
PORT = 65432  # Port to listen on (non-privileged ports are > 1023)
import subprocess
test = subprocess.Popen(["echo", "hell"], stdout=subprocess.PIPE)
output = test.communicate()[0]

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
	s.bind((HOST, PORT))
	s.listen()
	conn, addr = s.accept()
	with conn:
		#print(f"Connected by {addr}")
		while True:
			data = conn.recv(1024)
			print(data)
			#tucker = tuck_arms.Tuck("-t" if data == "happy" else "-u")
			#rospy.on_shutdown(tucker.clean_shutdown)
			#tucker.supervised_tuck()

			if not data:
				break
			conn.sendall(data)
