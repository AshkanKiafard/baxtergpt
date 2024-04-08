#!/usr/bin/env python

import rospy
from std_msgs.msg import String
import gestures_node as gn
import socket
import subprocess
import signal

class ServerNode:
    """
    Server for receiving instructions sent from the client to baxter 
    """
    def __init__(self, host, port):
        """
        Server constructor

        :param host: ip address of the host
        :param port: port number
        """
        
        self.host = host
        self.port = port
        self.client_socket = None
	self.should_connect = True
	
	signal.signal(signal.SIGINT, self.signal_handler)

	setup_cameras()

        rospy.init_node('server_node', anonymous=True)

        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.publisher = rospy.Publisher('socket_data', String, queue_size=20)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        rospy.loginfo("Server listening on %s:%s", str(self.host), str(self.port))

        self.sub = rospy.Subscriber("image_to_client", String, self.send_to_client)

    def start(self):
        """
        accept clients, starts receiving messages and publishes the received _data
        """

        while not rospy.is_shutdown() and self.should_connect:
	    client_socket, client_address = self.server_socket.accept()
	    client_socket.settimeout(6000)
	    subprocess.call("rosrun baxter_tools tuck_arms.py -u", shell=True)
	    self.client_socket = client_socket
	    rospy.loginfo("Connected to client: %s", str(client_address))
	     
	    while not rospy.is_shutdown() and self.should_connect:
	        data = client_socket.recv(1024)
	        if not data:
	            break

	        rospy.loginfo("Received _data from client: %s", data.decode())
	        self.publisher.publish(data.decode())

    def close(self):
        """
        closes the server
        """
        rospy.loginfo("Server closed!")
        self.client_socket.close()
        self.server_socket.close()

    def send_to_client(self, data):
        """
        sends an image to the client

        :param data: image data
        """
        self.client_socket.sendall(data.data)
        self.client_socket.sendall(b'end')

        rospy.loginfo("Sent the image to the client...")

    def signal_handler(self, sig, frame):
	self.should_connect = False
	self.close()

def setup_cameras():
    """
    stops left hand camera and starts head camera
    """
    try:
       close_camera("right_hand_camera")
       open_camera("head_camera", "1920x1080")
    except:
	pass

def open_camera(camera, res):
    cam = CameraController(camera)
    cam.resolution = res
    cam.open()


def close_camera(camera):
    cam = CameraController(camera)
    cam.close()

if __name__ == "__main__":
    # get the required parameters from the launch file
    PORT = rospy.get_param("port")
    IP = rospy.get_param("ip")

    server = ServerNode(IP, PORT)

    try:
        server.start()
        rospy.spin()
    except rospy.ROSInterruptException:
        server.close()
    