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
import numpy as np
import subprocess


class ImageSender:
    """
    Node for sending images to the client
    """
    def __init__(self):
        rospy.init_node('image_sender', anonymous=True)
	
        # setup_cameras()

        rospy.Subscriber("socket_data", String, self.listen_for_command)
        self.publisher = rospy.Publisher('image_to_client', String, queue_size=10)
        self.bridge = cv_bridge.CvBridge()
        self.subscriber = None

        rospy.spin()

    def handle_image(self, data):
        """
        publishes the image on the topic name 'image_to_client'

        @param data: image data
        """

        image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        encoded, buffer = cv2.imencode('.jpg', image)
        message = np.array(buffer).tobytes()
        self.publisher.publish(message)

        rospy.loginfo("published the image on '/image_to_client'")
        # stop the sub
        self.subscriber.unregister()

    def listen_for_command(self, data):
        """
        listener for command 'describe_image'
        """
        payload = json.loads(data.data)
        if "command" in payload.keys():
            if payload["command"] == "describe_image":

                rospy.loginfo("Taking an image...")
                self.subscriber = rospy.Subscriber("/cameras/head_camera/image", Image, self.handle_image)


def setup_cameras():
    """
    stops left hand camera and starts head camera
    """
    # close the left hand camera
    command = "rosrun baxter_tools camera_control.py -c left_hand_camera"
    subprocess.call(command, shell=True)
    # open head camera
    command = "rosrun baxter_tools camera_control.py -o head_camera"
    subprocess.call(command, shell=True)


if __name__ == "__main__":
    ImageSender()
