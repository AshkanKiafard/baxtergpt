#!/usr/bin/env python

import rospy
import os
import subprocess
import rospy
import numpy as np
import cv2
import cv_bridge
from sensor_msgs.msg import Image
from cv_bridge.core import CvBridge

face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

class HeadNode:

    def __init__(self):
        rospy.init_node('head_node', anonymous=True)
        # Set up a subscriber, publisher and CvBridge object
        self.pub = rospy.Publisher('face_detection', Image, queue_size=10)
        self.sub = rospy.Subscriber("/cameras/head_camera/image", Image, self.callback)
        self.cvbridge = CvBridge()

    def callback(self, data):
        # create an opencv image from the data
        cv_image = self.cvbridge.imgmsg_to_cv2(data, desired_encoding="passthrough")
        gray_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        faces = face_classifier.detectMultiScale(gray_image, 1.1, 5, minSize=(40, 40))
        if len(faces) > 0:
            x, y, w, h = faces[0]
            cv2.rectangle(cv_image, (x, y), (x + w, y + h), (0, 255, 0), 4)
            # TODO move baxis head
            print("right\n" if x > 385 else "left\n" if x < 15 else "", end="")
        ros_image = self.cvbridge.cv2_to_imgmsg(cv_image, "8UC4")
        self.pub.publish(ros_image)

if __name__ == "__main__":
    HeadNode()