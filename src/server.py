#!/usr/bin/env python

import rospy
from std_msgs.msg import String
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

    def start(self):
        """
        accept clients, starts receiving messages and publishes the received data
        """

        while not rospy.is_shutdown():
            client_socket, client_address = self.server_socket.accept()
            rospy.loginfo("Connected to client: %s", str(client_address))
             
            while not rospy.is_shutdown():
                try:
                    data = client_socket.recv(1024)
                    if not data:
                        break

                    rospy.loginfo("Received data from client: %s", data.decode())
                    self.publisher.publish(data.decode())

                except ConnectionResetError:
                    rospy.loginfo("Connection with client reset.")
                
                finally:
                    client_socket.close()

if __name__ == "__main__":
    PORT = 12345
    HOST = socket.gethostname()
    IP = socket.gethostbyname(HOST)

    server = ServerNode(IP, PORT)

    try:
        server.start()
    except rospy.ROSInterruptException:
        pass
    