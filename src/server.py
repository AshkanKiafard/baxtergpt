#!/usr/bin/env python

import rospy
from std_msgs.msg import String
import gestures_node as gn
import socket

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
        rospy.init_node('server_node', anonymous=True)
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.publisher = rospy.Publisher('socket_data', String, queue_size=10)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        rospy.loginfo("Server listening on %s:%s", str(self.host), str(self.port))

        self.client_socket = None
        rospy.Subscriber("image_to_client", String, self.send_to_client)


    def start(self):
        """
        accept clients, starts receiving messages and publishes the received _data
        """

        while not rospy.is_shutdown():
            client_socket, client_address = self.server_socket.accept()
            self.client_socket = client_socket
            rospy.loginfo("Connected to client: %s", str(client_address))
             
            while not rospy.is_shutdown():
                data = client_socket.recv(1024)
                if not data:
                    break

                rospy.loginfo("Received _data from client: %s", data.decode())
                self.publisher.publish(data.decode())

            client_socket.close()

    def close(self):
        rospy.loginfo("Server socket closed")
        self.server_socket.close()

    def send_to_client(self, data):
        if self.client_socket is not None:
            rospy.loginfo("Sending the image to the client...")
            # make payload for the socket
            message = (str(len(data.data))).encode().ljust(16) + data.data
            self.client_socket.sendall(message)


if __name__ == "__main__":
    PORT = 12345
    IP = "141.51.131.147"

    server = ServerNode(IP, PORT)

    try:
        server.start()
        rospy.spin()
    except rospy.ROSInterruptException:
        server.close()
    