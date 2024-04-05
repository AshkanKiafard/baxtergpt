#!/usr/bin/env python

import json
import rospy
import rospkg
import os
import cv2
import random
import cv_bridge
import threading
from std_msgs.msg import String
from sensor_msgs.msg import Range, Image
from time import sleep

"""
Support node for looping animations inbetween responds.
"""
class ScreenLoopNode:

    def __init__(self):
	rospy.init_node('screenloop_node', anonymous=True)
        rospy.Subscriber('screenloop_state', String, self.callback)
	rospy.Subscriber('socket_data', String, self.data_callback)
        rospack = rospkg.RosPack()

	self._publisher = rospy.Publisher("/robot/xdisplay", Image, latch=True, queue_size=10)
	self._pkg_path = rospack.get_path('baxtergpt')
	self._looping = True
	self._command = "out_of_scope"

	with open(self._pkg_path + "/resources/images/framerecords/commands.json", "r") as jfile:
		self._framerecords = json.load(jfile)
		jfile.close()

	while not rospy.is_shutdown():
		if self._looping:
			self._play_loop(self._command)

    def callback(self, data):
	state = data.data
	if state == "loop":
		self._looping = True
    	else:
		self._looping = False

    def data_callback(self, data):
	recieved = json.loads(data.data)
	if "command" in recieved.keys():
		self._command = recieved["command"]

    def _publish_image(self, filename):
        """
        Publishes a single image to Baxter's screen.

        @param filename: image file name
        """
        img = cv2.imread(os.path.join(self._pkg_path, "resources/images/" + filename))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="8UC3")
        self._publisher.publish(imgmsg)

    def _play_loop(self, loop_name):
	if loop_name in self._framerecords.keys():
		for frame in self._framerecords[loop_name]:
			if not self._looping or self._command != loop_name:
				break
			self._publish_image("/frames/" + loop_name + "_" + str(frame["frame"]) + ".png")
			sleep(frame["duration"])
			

if __name__ == "__main__":
    ScreenLoopNode()