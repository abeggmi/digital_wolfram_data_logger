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
    
    data2send = np.zeros(3000,dtype=np.int32)
    val_meas1 = 0;
    val_meas2 = 20;
    val_meas3 = 40;

    while True:
        data2send[0:1000]=np.int32(np.ones(1000)*val_meas1)
        data2send[1000:2000]=np.int32(np.ones(1000)*val_meas2)
        data2send[2000:3000]=np.int32(np.ones(1000)*val_meas3)
        val_meas1 = random.randint(-10,10);
        val_meas2 = random.randint(-10,10);
        val_meas3= random.randint(-10,10);

        

        data = struct.pack('iii',np.int32(val_meas1),np.int32(val_meas2),np.int32(val_meas3))
        sock.sendto(data,(UDP_IP,UDP_PORT))
        time.sleep(0.025)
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
        data_buf,addr = sock.recvfrom(4000)
        print("receive!")
        
        

        data = data_buf.decode()
        if (data=='start'):
           status = 'running'
        elif(data=='stop'):
            status = 'stopped'
        
        print(data_buf[0:10])
        print("status: %s" %status)

    

if __name__=='__main__':

    udp_receive_thread = threading.Thread(target=UDP_Receiver)
    udp_receive_thread.start()


    #udp_transmit_thread = threading.Thread(target=UDP_Transmitter)
    #udp_transmit_thread.start()
    
    

