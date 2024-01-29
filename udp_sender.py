import socket
import numpy as np
import json
import struct
import time

UDP_IP = "127.0.0.1"
UDP_PORT = 8585
message_buffer = "stop3333333333333333333333333333";
sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)





sock.sendto(message_buffer.encode(),(UDP_IP,UDP_PORT))

sock.close()