#!/usr/bin/env python

import json
import rospy
import rospkg
import os
import cv2
import random
import cv_bridge
from std_msgs.msg import String
from sensor_msgs.msg import Range, Image
from time import sleep

"""
Node for sending images to Baxter's screen.
"""

class ScreenNode:

    def __init__(self):
        rospy.init_node('screen_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)
	self._loop_publisher = rospy.Publisher("screenloop_state", String, queue_size=10)
        rospack = rospkg.RosPack()
	
	self._FRAMERATE = 0.1
        self._pkg_path = rospack.get_path('baxtergpt')
        self._publisher = rospy.Publisher("/robot/xdisplay", Image, latch=True, queue_size=10)
	with open(self._pkg_path + "/resources/images/framerecords/emotions.json", "r") as json_f:
		self._framerecords = json.load(json_f)
		json_f.close()

        self._data = {}

        rospy.spin()

    def callback(self, data):
        """
        Calls back when a message is received.

        @param data: payload
        """
        self._data = json.loads(data.data)

        if "audio_duration" in self._data.keys() and "emotion" in self._data.keys():
	    emotion = self._data["emotion"]
	    if emotion in self._framerecords.keys():
		for frame in self._framerecords[emotion]:
			 self._publish_image("/frames/" + emotion + "_" + str(frame["frame"]) + ".png")
			 sleep(frame["duration"])
		self._loop_publisher.publish("stop")
	    else:
		self._loop_publisher.publish("loop")

        else:
            rospy.logwarn("Data does not contain emotion info!")

    def _publish_image(self, filename):
        """
        Publishes a single image to Baxter's screen.

        @param filename: image file name
        """
        img = cv2.imread(os.path.join(self._pkg_path, "resources/images/" + filename))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="8UC3")
        self._publisher.publish(imgmsg)

if __name__ == "__main__":
    ScreenNode()
