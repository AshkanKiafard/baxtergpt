#!/usr/bin/env python

import rospy
from std_msgs.msg import String
import gestures_node as gn
import socket
import subprocess
from baxter_interface.camera import CameraController

class ServerNode:
    """
    Server for receiving instructions sent from the client to Baxter.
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
        Accept clients, starts receiving messages and publishes the received _data.
        """

        while not rospy.is_shutdown():
	    try:
		    client_socket, client_address = self.server_socket.accept()
		    client_socket.settimeout(6000)
		    subprocess.call("rosrun baxter_tools tuck_arms.py -u", shell=True)
		    self.client_socket = client_socket
		    rospy.loginfo("Connected to client: %s", str(client_address))
		     
		    while not rospy.is_shutdown():
			data = client_socket.recv(1024)
			if not data:
			    break

			rospy.loginfo("Received _data from client: %s", data.decode())
			self.publisher.publish(data.decode())
	    except Exception as e:
		pass

    def close(self):
        """
        Closes the server.
        """
        rospy.loginfo("Server closed!")
        self.client_socket.close()
        self.server_socket.close()

    def send_to_client(self, data):
        """
        Sends an image to the client.

        :param data: image data
        """
        self.client_socket.sendall(data.data)
        self.client_socket.sendall(b'end')

        rospy.loginfo("Sent the image to the client...")

def setup_cameras():
    """
    Stops left hand camera and starts head camera.
    """
    try:
        close_camera("left_hand_camera")
    except Exception as e:
	pass

    try:
        open_camera("head_camera", (1280, 800))
    except Exception as e:
        print(e)
    

def open_camera(camera, res):
    cam = CameraController(camera)
    cam.resolution = res
    if not cam._open:
    	cam.open()


def close_camera(camera):
    cam = CameraController(camera)
    cam.close()

if __name__ == "__main__":
    # Get the required parameters from the launch file
    PORT = rospy.get_param("port")
    IP = rospy.get_param("ip")

    server = ServerNode(IP, PORT)

    try:
        server.start()
        rospy.spin()
    except rospy.ROSInterruptException:
        server.close()
    