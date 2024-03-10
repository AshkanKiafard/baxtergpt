#!/usr/bin/python3

from pyautogui import press, hotkey, typewrite
import socket

HOST = "141.51.131.141"
PORT = 65432
PATH = "/ros_ws/src/baxter_examples/scripts"
#TODO: Relocate scripts to the project folder (resources/scripts/records)!

def run_server():
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
		s.bind((HOST, PORT))
		s.listen()
		conn, addr = s.accept()
		while True:
			data = conn.recv(1024)
			data_string = to_string(data)
			print(data_string)
			move_arms_nowait(data_string)
			move_face(data_string)

			if not data:
				move_tuck("-t")
				#TODO: Close terminals
				break

def to_string(data):
	return str(data).lower().replace("b'","").replace("'","").strip()

def move_face(data_string):
	try:
		switch_tab(0)
		typewrite(f"rosrun baxter_examples xdisplay_image.py -f face_{data_string}.jpg")
		press("enter")
		switch_tab(1)
	except Exception as e:
		pass

def move_arms_nowait(data_string):
	try:
		typewrite(f"rosrun baxter_examples joint_position_file_playback.py -f test_{data_string}.csv")
		press("enter")
	except Exception as e:
		pass

def move_arms(data_string):
	typewrite(f"rosrun baxter_examples joint_position_file_playback2.py -f test_{data_string}.csv")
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
	hotkey("ctrl", "pgdn") if tab_nr else hotkey("ctrl", "pgup")

def launch_terminals():
	for _ in range(2):
		hotkey("ctrl", "shift", "t")
		typewrite("baxter")
		press("enter")
		allocate_path(PATH)

if __name__ == "__main__":
	launch_terminals()
	#move_tuck("-u")
	move_arms("resources/records/test_wait.csv")
	run_server()
