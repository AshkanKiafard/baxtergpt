#!/usr/bin/env python

import os
import subprocess
import rospy
import numpy as np
import cv2
import cv_bridge
from sensor_msgs.msg import Image
from cv_bridge.core import CvBridge
import baxter_interface
from time import sleep

face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

class HeadNode:
    """
    Node that allows Baxter's head to follow user's position.
    """
    def __init__(self):
        rospy.init_node('head_node', anonymous=True)
	self.rot = 0
        self.head = baxter_interface.Head()
	self.no_face = 0
        # Set up a subscriber, publisher and CvBridge object
        # self.pub = rospy.Publisher('face_detection', Image, queue_size=10)
        self.sub = rospy.Subscriber("/cameras/head_camera/image", Image, self.callback)
        self.cvbridge = CvBridge()
	self.set_neutral()
	rospy.spin()

    def set_neutral(self):
        """
        Sets the head back into a neutral pose.
        """
        self.head.set_pan(0.0)

    def turn_head(self, angle):
	"""
        Rotates head to a specific angle.
        """
	self.head.set_pan(angle, speed=1, timeout=0)

    def callback(self, data):
        """
        Recieves image from the head camera and searches for the user's head.
        """
        # create an opencv image from the data
        cv_image = self.cvbridge.imgmsg_to_cv2(data, desired_encoding="passthrough")
        gray_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        faces = face_classifier.detectMultiScale(gray_image, 1.1, 5, minSize=(40, 40))
        faces = [(x, y, w, h) for x, y, w, h in faces if w > 100]
        if len(faces) > 0:
	    self.no_face = 0
            x, y, w, h = faces[-1]
            # cv2.rectangle(cv_image, (x, y), (x + w, y + h), (0, 255, 0), 4)
	    to_turn = 0
	    if x < 400:
		to_turn = self.rot + 0.05
	    elif x > 600:
		to_turn = self.rot - 0.05
	    else: 
		to_turn = self.rot
	    if -1 <= to_turn and to_turn <= 1:
		self.rot = to_turn
		self.turn_head(to_turn) 
	else:
	    self.no_face += 1
	    if self.no_face > 50:
		self.rot = 0
	    	self.set_neutral()
        # ros_image = self.cvbridge.cv2_to_imgmsg(cv_image, "8UC4")
        # self.pub.publish(ros_image)

if __name__ == "__main__":
    HeadNode()