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
				data_string = str(data).lower().strip()
				print(data_string)
				if "greeting" in data_string:
					move_arms("test_hi.csv")
				if "happy" in data_string:
					move_arms("test_happy.csv")
				else:
					move_arms("test_sad.csv")
				if not data:
					tuck_command("-t")
					break

def launch():
	hotkey("ctrl", "shift", "t")
	typewrite("baxter")
	press("enter")

def tuck_command(command):
	typewrite("rosrun baxter_tools tuck_arms.py " + command)
	press("enter")

def move_arms(path):
	typewrite("rosrun baxter_examples joint_position_file_playback.py -f " + path)
	press("enter")

def move_arms2(path):
	typewrite("rosrun baxter_examples joint_position_file_playback2.py -f " + path)
	press("enter")

def move_to_path(path):
	path_list = path.split("/")
	for p in path_list:
		typewrite("cd " + p)
		press("enter")

if __name__ == "__main__":
	launch()
	tuck_command("-u")
	move_to_path("/home/ies/ros_ws/src/baxter_examples/scripts")
	move_arms2("test_wait.csv")
	server()
