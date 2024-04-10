#!/usr/bin/env python

import rospy
import baxter_interface
from baxter_interface import CHECK_VERSION
from std_msgs.msg import String
import os
import rospkg
import json
import subprocess
import signal
import sys
import random
from time import sleep
import pandas as pd
import random

r = rospkg.RosPack()
pkg_path = r.get_path('baxtergpt')
emotions = {'neutral': 5}


class GesturesNode(object):
    """
    Node used for moving Baxter's hands.
    """
    def __init__(self):
        signal.signal(signal.SIGINT, self._signal_handler)

        rospy.init_node('gestures_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)

        self.data = {}
	self.baxter_emotion = ""
        # gripper and limb data
        self.dataframe = pd.DataFrame()
        self.left_limb = baxter_interface.Limb("left")
        self.right_limb = baxter_interface.Limb("right")
        self.left_gripper = baxter_interface.Gripper("left")
        self.right_gripper = baxter_interface.Gripper("right")

        if self.left_gripper.error():
            self.left_gripper.reset()
        if self.right_gripper.error():
            self.right_gripper.reset()
        if (not self.left_gripper.calibrated() and
                self.left_gripper.type() != 'custom'):
            self.left_gripper.calibrate()
        if (not self.right_gripper.calibrated() and
                self.right_gripper.type() != 'custom'):
            self.right_gripper.calibrate()

        rospy.spin()

    def callback(self, data):
	"""
	Recieves data from server and reads its emotion and audio duration values.
	"""
        self.data = json.loads(data.data)
	
	audio_duration = 2
        if self.data["audio_duration"]:
            audio_duration = self.data["audio_duration"]

        emotion = "sigma female"
        if self.data["emotion"]:
            emotion = self.data["emotion"]

	self.baxter_emotion = emotion
	if emotion != "thinking":
		if emotion in ["looking", "goodbye", "highfive"]:
		    audio_duration = 10
		
		path = os.path.join(pkg_path, "resources/records/" + emotion + ".csv")
		if os.path.exists(path):
		    self.read_csv_file(path)
		    self.preprocess_dataframe_and_run(audio_duration)
		elif emotion in emotions:
		    num = random.randint(1, emotions[emotion])
		    path = os.path.join(pkg_path, "resources/records/" + emotion + str(num) + ".csv")
		    if os.path.exists(path):
		        self.read_csv_file(path)
		        self.preprocess_dataframe_and_run(audio_duration, random_play=True, emotion=emotion, last_num=num)

		# go to wait after each emotion
		if emotion is not None and emotion not in ["goodbye", "sigma female", "looking"]:
		    pass
		    # path = os.path.join(pkg_path, "resources/records/wait.csv")
		    # self.read_csv_file(path)
		    # self.preprocess_dataframe_and_run(1)
	else:
		path = os.path.join(pkg_path, "resources/records/thinking.csv")
		self.read_csv_file(path)
		endless_run("thinking")

        if self.data["command"] == "stop":
            tuck_arms("t")
    
    def endless_run(emotion):
	while self.baxter_emotion == emotion:
		preprocess_dataframe_and_run(1)
		
    def preprocess_dataframe_and_run(self, audio_duration, random_play=False, emotion="", last_num=0):
        """
        Preprocesses the table to match the time.

        :param audio_duration: audio file duration in seconds
        """
        self.dataframe["time"] = self.dataframe["time"].round(decimals=2)
        audio_duration = round(audio_duration, 1)

        if audio_duration > 0:
            # cut dataframe up to audio duration
            if audio_duration < self.dataframe["time"].values[-1]:
                if audio_duration in self.dataframe["time"].values:
                    index = self.dataframe.index[self.dataframe["time"] == audio_duration].tolist()[0]
                    self.dataframe = self.dataframe.iloc[:index]
                    self.run()

            # repeat the gesture as long as audio duration
            else:
                gesture_length = self.dataframe["time"].values[-1]
                audio_duration = audio_duration - gesture_length
		if random_play:
			num = random.choice([x+1 for x in range(emotions[emotion]) if x != last_num])
			path = os.path.join(pkg_path, "resources/records/" + emotion + str(num) + ".csv")
			if os.path.exists(path):
			     self.read_csv_file(path)
			last_num = num
                self.run()
                # recursive run for the rest of the time
                self.preprocess_dataframe_and_run(audio_duration, random_play=random_play, emotion=emotion, last_num=last_num)

    def read_csv_file(self, filepath):
        """
        Reads the csv table using a pandas.dataframe.

        :param filepath: path the csv file
        """
        self.dataframe = pd.read_csv(filepath)

    def run(self):
        """
        Runs the gestures using the table joint positions.
        """
        start_time = rospy.get_time()
        left = self.dataframe[["left_s0", "left_s1", "left_e0", "left_e1", "left_w0", "left_w1", "left_w2"]]
        right = self.dataframe[["right_s0", "right_s1", "right_e0", "right_e1", "right_w0", "right_w1", "right_w2"]]

        for index, row in self.dataframe.iterrows():
            while (rospy.get_time() - start_time) < row["time"]:
                left_limb_positions = left.iloc[index].to_dict()
                right_limb_positions = right.iloc[index].to_dict()

                self.left_limb.set_joint_positions(left_limb_positions)
                self.right_limb.set_joint_positions(right_limb_positions)
                self.left_gripper.command_position(row['left_gripper'])
                self.right_gripper.command_position(row['right_gripper'])

                if rospy.is_shutdown():
                    print("\n Aborting - ROS shutdown")
                    break


    def _tuck_arms(self, par):
	"""
	Tucks Baxter's arms.
	"""
	command = "rosrun baxter_tools tuck_arms.py -" + par
	subprocess.call(command, shell=True)


    def _signal_handler(self, sig, frame):
	"""
	Used to tuck Baxter's arms befire closing the server.
	"""
	tuck_arms("t")


if __name__ == '__main__':
    node = GesturesNode()