#!/usr/bin/env python
import rospy
from std_msgs.msg import String


class GestureNode:
    def __init__(self):
        rospy.init_node('gesture_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)
        self.current_emotion = ""
        rospy.spin()

    def callback(self, data):
        self.current_emotion = data.data
        rospy.loginfo("current emotion: " + data.data)
        self.current_emotion = data.data
        self.handle_emotion()

    def handle_emotion(self):
        if self.current_emotion == "happy":
            pass


if __name__ == "__main__":
    GestureNode()

