#!/usr/bin/python3

import os
from pyautogui import press, hotkey, typewrite
import socket
# import tuck_arms

HOST = "141.51.131.141"  # Standard loopback interface address (localhost)
PORT = 65432  # Port to listen on (non-privileged ports are > 1023)
PATH = "/ros_ws/src/baxter_examples/scripts"

def server():
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
		s.bind((HOST, PORT))
		s.listen()
		conn, addr = s.accept()
		with conn:
			while True:
				data = conn.recv(1024)
				data_string = str(data).lower().replace("b#","").replace("#","").strip()
				print(data_string)
				move_arms_nonstop(f"test_{data_string}.csv")
				switch_tab(0)
				move_face(f"face_{data_string}.jpg")
				switch_tab(1)
				if not data:
					move_tuck("-t")
					break

def move_face(path):
	try:
		typewrite("rosrun baxter_examples xdisplay_image.py -f " + path)
		press("enter")
	except e:
		pass

def move_arms_nonstop(path):
	try:
		typewrite("rosrun baxter_examples joint_position_file_playback.py -f " + path)
		press("enter")
	except e:
		pass

def move_arms(path):
	typewrite("rosrun baxter_examples joint_position_file_playback2.py -f " + path)
	press("enter")

def move_tuck(command):
	typewrite("rosrun baxter_tools tuck_arms.py " + command)
	press("enter")

def allocate_path(path):
	path_list = path.split("/")
	for p in path_list:
		typewrite("cd " + p)
		press("enter")

def switch_tab(tab_nr):
	if tab_nr:
		hotkey("ctrl", "pgdn")
	else:
		hotkey("ctrl", "pgup")

def launch():
	hotkey("ctrl", "shift", "t")
	typewrite("baxter")
	press("enter")
	allocate_path(PATH)

if __name__ == "__main__":
	launch()
	launch()
	#move_tuck("-u")
	move_arms("test_wait.csv")
	server()
