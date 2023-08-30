import socket
import numpy as np
import json
import struct
import time

UDP_IP = "127.0.0.1"
UDP_PORT = 8585
MESSAGE = "Blabla!"
sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)

# time interval is 60 s, signal 1: sinus, signal 2: cosine, signal 3: saw

t = 0;

for i in range(600):
    val_meas1 = np.float32(np.sin(t))
    val_meas2 = np.float32(np.cos(t))
    val_meas3 = np.float32(t%10)

    data = struct.pack('fff',val_meas1,val_meas2,val_meas3)
    sock.sendto(data,(UDP_IP,UDP_PORT))
    time.sleep(0.1)
    t+=1



#print("UDP target port: %s" % UDP_PORT)
#print("message: %s"% MESSAGE)


array_of_floats =np.float32([5.5,0.1,18.5])
#print(array_of_floats)

#data = json.dumps(array_of_floats).encode()

data = struct.pack('fff',array_of_floats[0],array_of_floats[1], array_of_floats[2])

print(bytes(data))


#sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
#sock.sendto(data,(UDP_IP,UDP_PORT))
