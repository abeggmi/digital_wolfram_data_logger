import socket
import numpy as np
import json
import struct

UDP_IP = "127.0.0.1"
UDP_PORT = 8585
MESSAGE = "Blabla!"

#print("UDP target port: %s" % UDP_PORT)
#print("message: %s"% MESSAGE)


array_of_floats =np.float32([5.5,0.1,18.5])
#print(array_of_floats)

#data = json.dumps(array_of_floats).encode()

data = struct.pack('fff',array_of_floats[0],array_of_floats[1], array_of_floats[2])

print(bytes(data))


sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
sock.sendto(data,(UDP_IP,UDP_PORT))
