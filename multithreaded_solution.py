import threading
import time
import socket
import numpy as np
import struct
import random

class DataLogger():
    
    def __init__():
        system_status='stopped'
        

def UDP_Transmitter():

    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    MESSAGE = "Blabla!"
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)

    # time interval is 60 s, signal 1: sinus, signal 2: cosine, signal 3: saw
    t = 0;

    while True:
        val_meas1 = random.randint(0,10)#np.float32(np.sin(t))
        val_meas2 = random.randint(0,10)#np.float32(np.cos(t))
        val_meas3 = random.randint(0,10)#np.float32(t%10)

        data = struct.pack('iii',val_meas1,val_meas2,val_meas3)
        sock.sendto(data,(UDP_IP,UDP_PORT))
        time.sleep(0.1)
        t+=1
        
        if (t>600):
            t = 0;
        

def UDP_Receiver():

    status = 'running'
    UDP_IP = "127.0.0.1"
    UDP_PORT = 5005
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.bind((UDP_IP,UDP_PORT))
    
    print("hello from receiver")

    while True:
        data_buf,addr = sock.recvfrom(1024)

        data = data_buf.decode()
        if (data=='start'):
            status = 'running'
        elif(data=='stop'):
            status = 'stopped'
        
        print(data)
        print("status: %s" %status)

    

if __name__=='__main__':

    udp_receive_thread = threading.Thread(target=UDP_Receiver)
    udp_receive_thread.start()


    udp_transmit_thread = threading.Thread(target=UDP_Transmitter)
    udp_transmit_thread.start()
    
    

