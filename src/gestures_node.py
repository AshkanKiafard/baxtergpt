#!/usr/bin/env python

import rospy
import baxter_interface
from baxter_interface import CHECK_VERSION
from std_msgs.msg import String
import os
import rospkg
import json
import subprocess
import signal
import sys
import random
from time import sleep

r = rospkg.RosPack()
pkg_path = r.get_path('baxtergpt')
emotions = {'neutral': 2}


class GesturesNode(object):
    def __init__(self):
        # untuck
        tuck_arms("u")
        signal.signal(signal.SIGINT, signal_handler)
        rospy.init_node('gestures_node', anonymous=True)
        rospy.Subscriber("socket_data", String, self.callback)

        self.data = {}
        rospy.spin()

    def callback(self, data):
        """
        call back function when socket _data are received
        @param data: payload
        """
        self.data = json.loads(data.data)
        if "emotion" in self.data:
            if self.data["emotion"]:
                emotion = str(self.data["emotion"])
		duration = 1
		if self.data["audio_duration"]:
		     duration = int(self.data["audio_duration"])
                play_animation(emotion, duration)
                if self.data["command"] == "stop":
                    stop()


def try_float(x):
    try:
        return float(x)
    except ValueError:
        return None


def play_animation(emotion, duration):
    path = os.path.join(pkg_path, "resources/records/" + emotion + ".csv")
    should_wait = False if emotion.lower() == "wait" else True
    if os.path.exists(path):
        map_file(path, duration, should_wait)
    else:
        if emotion in emotions.keys():
            num = random.randint(1, emotions[emotion])
            play_animation(emotion + str(num), duration, True)
        else:
            play_animation("wait", 1, False)


def clean_line(line, names):
    """
    Cleans a single line of recorded joint positions

    @param line: the line described in a list to process
    @param names: joint name keys
    """
    # convert the line of strings to a float or None
    line = [try_float(x) for x in line.rstrip().split(',')]
    # zip the values with the joint names
    combined = zip(names[1:], line[1:])
    # take out any tuples that have a none value
    cleaned = [x for x in combined if x[1] is not None]
    # convert it to a dictionary with only valid commands
    command = dict(cleaned)
    left_command = dict((key, command[key]) for key in command.keys()
                        if key[:-2] == 'left_')
    right_command = dict((key, command[key]) for key in command.keys()
                         if key[:-2] == 'right_')
    return (command, left_command, right_command, line)


def map_file(path, duration, should_wait):
    left = baxter_interface.Limb('left')
    right = baxter_interface.Limb('right')
    grip_left = baxter_interface.Gripper('left', CHECK_VERSION)
    grip_right = baxter_interface.Gripper('right', CHECK_VERSION)
    rate = rospy.Rate(100)

    if grip_left.error():
        grip_left.reset()
    if grip_right.error():
        grip_right.reset()
    if (not grip_left.calibrated() and
            grip_left.type() != 'custom'):
        grip_left.calibrate()
    if (not grip_right.calibrated() and
            grip_right.type() != 'custom'):
        grip_right.calibrate()

    print("Playing: %s" % (path,))
    with open(path, 'r') as f:
        lines = f.readlines()
    keys = lines[0].rstrip().split(',')

    i = 1
    start_time = rospy.get_time()
    while i < len(lines):
        values = lines[i]
        i += 2000/duration

        cmd, lcmd, rcmd, values = clean_line(values, keys)
        # command this set of commands until the next frame
        while (rospy.get_time() - start_time) < values[0]:
            if rospy.is_shutdown():
                print("\n Aborting - ROS shutdown")
                return False
            if len(lcmd):
                left.set_joint_positions(lcmd)
            if len(rcmd):
                right.set_joint_positions(rcmd)
            if ('left_gripper' in cmd and
                    grip_left.type() != 'custom'):
                grip_left.command_position(cmd['left_gripper'])
            if ('right_gripper' in cmd and
                    grip_right.type() != 'custom'):
                grip_right.command_position(cmd['right_gripper'])
    if should_wait:
    	play_animation("wait", 1)
    return True


def tuck_arms(par):
    command = "rosrun baxter_tools tuck_arms.py -" + par
    subprocess.call(command, shell=True)

def turn_head(par):
    command = "rosrun baxter_examples head_wobbler.py -" + par
    subprocess.call(command, shell=True)


def signal_handler(sig, frame):
    tuck_arms("t")


def stop():
    path = os.path.join(pkg_path, "resources/records/open.csv")
    map_file(path, 1)
    tuck_arms("t")


if __name__ == '__main__':
    GesturesNode()
    print("Getting robot state... ")
    rs = baxter_interface.RobotEnable(CHECK_VERSION)
    init_state = rs.state().enabled


    def clean_shutdown():
        print("\nExiting example...")
        if not init_state:
            print("Disabling robot...")
            rs.disable()


    rospy.on_shutdown(clean_shutdown)

    print("Enabling robot... ")
    rs.enable()
