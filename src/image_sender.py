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


class ImageSender:
    """
    Node for sending images to the client
    """
    def __init__(self):
        rospy.init_node('image_sender', anonymous=True)

        rospy.Subscriber("socket_data", String, self.listen_for_command)
        self.publisher = rospy.Publisher('image_to_client', String, queue_size=10)
        self.bridge = cv_bridge.CvBridge()
        self._data = {}

        rospy.spin()

    def handle_image(self, data):
        """

        @param data: payload
        """

        image = self.bridge.imgmsg_to_cv2(data, "passthrough")
        encoded, buffer = cv2.imencode('.jpg', image)
        message = np.array(buffer).tostring()

        self.publisher.publish(message)
        rospy.loginfo("Encoding the image")

    def listen_for_command(self, data):
        payload = json.loads(data.data)
        if "command" in payload.keys():
            if payload["command"] == "describe_image":
                rospy.loginfo("Taking an image...")
                rospy.Subscriber("/cameras/right_hand_camera/image", Image, self.handle_image)


if __name__ == "__main__":
    ImageSender()
