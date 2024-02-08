import socket
import numpy as np
import json
import struct
import time

UDP_IP = "127.0.0.1"
UDP_PORT = 8585
message_buffer = bytearray(b'\x00'*32)

message_buffer[:5]=b'stop'

characters_to_store = 5



message_buffer[5:5+characters_to_store]=b'makoa'



print(len(message_buffer))

sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)





sock.sendto(message_buffer,(UDP_IP,UDP_PORT))

sock.close()