#!/usr/bin/env python

from std_msgs.msg import String
import rospy
import rospkg
import os
import cv2
import cv_bridge
from sensor_msgs.msg import Range, Image
import json
from time import sleep


class ScreenNode:
    _PLAYTIME = 63
    _FRAME_DURATION = 0.1
    """
    Node for sending images and animations to Baxter screen.
    """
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
        Calls back when a message is received

        @param data: payload
        """
        self._data = json.loads(data.data)

        if "emotion" in self._data.keys():
            for i in range(self._PLAYTIME):
                self._publish_image("/anim/wait_"+str(i+1)+".png")
                sleep(self._FRAME_DURATION)
        else:
            rospy.logwarn("Data does not contain emotion info!")

    def _publish_image(self, filename):
        """
        Publishes a single image to baxter screen.

        @param filename: image file name
        """
        img = cv2.imread(os.path.join(self._pkg_path, "resources/images/" + filename))
        # img = cv2.resize(img, (1024, 600))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="8UC3")
        # rospy.loginfo("Image published to Baxter screen!")
        self._publisher.publish(imgmsg)


if __name__ == "__main__":
    ScreenNode()
