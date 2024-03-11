#!/usr/bin/env python

from std_msgs.msg import String
import rospy
import rospkg
import os
import cv2
import cv_bridge
from sensor_msgs.msg import Range, Image


class ScreenNode:
    def __init__(self):
        rospy.init_node('screen_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)
        self.publisher = rospy.Publisher("/robot/xdisplay", Image, latch=True, queue_size=10)
        self.current_emotion = ""
        rospy.spin()

    def callback(self, data):
        self.current_emotion = data.data
        rospy.loginfo("current emotion: " + data.data)
        self.current_emotion = data.data
        self.handle_emotion()

    def handle_emotion(self):
        if self.current_emotion == "happy":
            self.publish_image(path="/happy.png")

    def publish_image(self, path):
        r = rospkg.RosPack()
        pkg_path = r.get_path('baxtergpt')
        # load success image
        img = cv2.imread(os.path.join(pkg_path, "resources/images/" + path))
        img = cv2.resize(img, (1024, 600))
        imgmsg = cv_bridge.CvBridge().cv2_to_imgmsg(img, encoding="bgr8")
        rospy.loginfo("image displayed!")
        self.publisher.publish(imgmsg)


if __name__ == "__main__":
    ScreenNode()
