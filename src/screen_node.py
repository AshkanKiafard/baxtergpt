#!/usr/bin/env python

from std_msgs.msg import String
import rospy
import rospkg
import os
import cv2
import cv_bridge
from sensor_msgs.msg import Range, Image
import json


class ScreenNode:
    """
    Node for sending the emotion images to baxter screen
    """
    def __init__(self):
        rospy.init_node('screen_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)
        self.publisher = rospy.Publisher("/robot/xdisplay", Image, latch=True, queue_size=10)
        self.data = {}
        rospy.spin()

    def callback(self, data):
        """
        calls back when a message is received

        @param data: payload
        """
        self.data = json.loads(data.data)

        if "emotion" in self.data.keys():
            if self.data["emotion"] == "happy":
                self.publish_image(filename="happy.png")
        else:
            rospy.logwarn("data does not contain emotion info!")

    def publish_image(self, filename):
        """
        publishes the image to baxter screen

        @param filename: image file name
        """
        r = rospkg.RosPack()
        pkg_path = r.get_path('baxtergpt')
        # load success image
        img = cv2.imread(os.path.join(pkg_path, "resources/images/" + filename))
        img = cv2.resize(img, (1024, 600))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="bgr8")
        rospy.loginfo("Image published to baxter screen!")
        self.publisher.publish(imgmsg)


if __name__ == "__main__":
    ScreenNode()
