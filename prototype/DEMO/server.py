#!/usr/bin/python3

import os
from pyautogui import press, hotkey, typewrite
import socket
# import tuck_arms

HOST = "141.51.131.141"  # Standard loopback interface address (localhost)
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
					tuck_command("-u")
				else:
					tuck_command("-t")
				if not data:
					break

				conn.sendall(data)

def launch():
	hotkey("ctrl", "shift", "t")
	typewrite("baxter")
	press("enter")

def tuck_command(command):
	typewrite("rosrun baxter_tools tuck_arms.py " + command)
	press("enter")

def move_arms(path):
	typewrite("rosrun baxter_examples joint_position_file_playback.py -f " + command)
	press("enter")

if __name__ == "__main__":
	launch()
	server()