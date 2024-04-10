#!/usr/bin/env python

import json
import rospy
import rospkg
import os
import cv2
import random
import signal
import cv_bridge
from std_msgs.msg import String
from sensor_msgs.msg import Range, Image
from time import sleep

class ScreenNode:
    """
    Node for sending facial animations to Baxter's screen.
    """
    def __init__(self):
        rospy.init_node('screen_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)
	signal.signal(signal.SIGINT, self._signal_handler)
	self._loop_publisher = rospy.Publisher("screenloop_state", String, queue_size=10)
        rospack = rospkg.RosPack()
	
        self._pkg_path = rospack.get_path('baxtergpt')
        self._publisher = rospy.Publisher("/robot/xdisplay", Image, latch=True, queue_size=10)

	with open(self._pkg_path + "/resources/images/framerecords/faces.json", "r") as json_f:
		self._framerecords = json.load(json_f)
		json_f.close()

	self._face = 'intro_outro'
	self._loop = True

	while self._loop:
		self._play_loop(self._face)
	
    def callback(self, data):
	"""
	Recieves data from server and reads its face value.
	"""
	recieved = json.loads(data.data)
	if "face" in recieved.keys():
		self._face = recieved["face"]
		if self._face in ["greeting", "goodbye"]:
			self._face = "happy"

    def _play_loop(self, face):
	"""
	Plays an animation loop until the next face is send.
	"""
	if face in self._framerecords.keys():
		for frame in self._framerecords[face]:
			if self._face is not face:
				break

			self._publish_image(face + "_" + str(frame["frame"]) + ".png")
			sleep(frame["duration"])

    def _signal_handler(self, sig, frame):
	"""
	Used to show an outro animation before closing the server.
	"""
	self._loop = False
	self._face = 'intro_outro'
	self._play_loop('intro_outro')

    def _publish_image(self, filename):
        """
        Publishes a single image to Baxter's screen.

        @param filename: image file name
        """
        img = cv2.imread(os.path.join(self._pkg_path, "resources/images/frames/" + filename))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="8UC3")
        self._publisher.publish(imgmsg)

if __name__ == "__main__":
    ScreenNode()
