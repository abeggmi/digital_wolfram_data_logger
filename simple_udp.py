import socket
import time
import struct

UDP_IP = "127.0.0.1"
UDP_PORT = 5006
sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
sock.bind((UDP_IP,UDP_PORT))
ARRAY_SIZE = 1000

print("connected")
start = time.time()
i = 0

while True:
    
    
    data,addr = sock.recvfrom(ARRAY_SIZE*4);
    
    float_array = struct.unpack(f'{ARRAY_SIZE}f',data)
    
    
    i+=1;
    if (i==100):
        print(time.time()-start)
        print("first element: ", float_array[0])
        i = 0
