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
        rospack = rospkg.RosPack()

        self._pkg_path = rospack.get_path('baxtergpt')
        self._publisher = rospy.Publisher("/robot/xdisplay", Image, latch=True, queue_size=10)
        self._data = {}

        rospy.spin()

    def callback(self, data):
        """
        Calls back when a message is received.

        @param data: payload
        """
        self._data = json.loads(data.data)

        if "audio_duration" in self._data.keys() and "emotion" in self._data.keys():
            playtime = int(self._data["audio_duration"])
            keyframes = [random.randint(1, 6) for x in range(playtime * 24)]
            frame_duration = 24 / (playtime * 60)
            print(keyframes, len(keyframes))
            for frame in keyframes:
                self._publish_image("/talk_frames/frame_" + str(frame) + ".png")
                if frame == 4:
                    sleep(0.1)
                else:
                    sleep(frame_duration)
        else:
            rospy.logwarn("Data does not contain emotion info!")

    def _publish_image(self, filename):
        """
        Publishes a single image to baxter screen.

        @param filename: image file name
        """
        img = cv2.imread(os.path.join(self._pkg_path, "resources/images/" + filename))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="8UC3")
        self._publisher.publish(imgmsg)


if __name__ == "__main__":
    ScreenNode()
