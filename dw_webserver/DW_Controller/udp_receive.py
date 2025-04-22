import socket
import time
from load_data import ChannelDataContainer
import matplotlib.pyplot as plt

 # Open UDP Socket and send start messag
def start_measurement():
    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:5]=b'start'
    message_buffer[5:]=b'dummy'

    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
    
    # close socket
    sock.close()

def stop_measurement():

    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:4]=b'stop'
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
    sock.close()


def udp_receiver():
    
    print("UDP Receiver started")
    UDP_IP = "127.0.0.1"
    UDP_PORT = 5006
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.bind((UDP_IP,UDP_PORT))
   
    
    ARRAY_SIZE = 6000
    i = 0;
    

    channelDataContainer = ChannelDataContainer()

    nr_of_receptions = 0;
    last_timestamp = 0;

    
    values_ch0 = []
    values_ch1 = [] 
    values_ch2 = []
    values_ch3 = []
    values_ch4 = []
    values_ch5 = []
    values_ch6 = []
    values_ch7 = []
    while nr_of_receptions<10:

        data, addr = sock.recvfrom(6000)
        

        start = time.time()
        channelDataContainer.runParsing(data, len(data))
        stop = time.time()
        elapsed_time = stop-start;

        print(f"reception {nr_of_receptions} took {elapsed_time}")

        # get channel number
        # index = 0;
        # channel = data[index];
        # index += 1;
        
        # # get number of values
        # nr_of_values = int.from_bytes(data[index:index+2], byteorder='little', signed=False)
        # index+=2;
        
        # # get timestamp
        # timestamp = int.from_bytes(data[index:index+4], byteorder='little', signed=False)
        # index+=4;

        # print(f"channel {channel} nr_of_values {nr_of_values} timestamp diff {timestamp-last_timestamp}")
        # last_timestamp = timestamp

        nr_of_receptions+=1;
    
        for i in range(len(channelDataContainer.dataCH0)):
            values_ch0.append(channelDataContainer.dataCH0[i])
        for i in range(len(channelDataContainer.dataCH1)):
            values_ch1.append(channelDataContainer.dataCH1[i])
        for i in range(len(channelDataContainer.dataCH2)):
            values_ch2.append(channelDataContainer.dataCH2[i])
        for i in range(len(channelDataContainer.dataCH3)):
            values_ch3.append(channelDataContainer.dataCH3[i])
        for i in range(len(channelDataContainer.dataCH4)):
            values_ch4.append(channelDataContainer.dataCH4[i])
        for i in range(len(channelDataContainer.dataCH5)):
            values_ch5.append(channelDataContainer.dataCH5[i])
        for i in range(len(channelDataContainer.dataCH6)):
            values_ch6.append(channelDataContainer.dataCH6[i])
        for i in range(len(channelDataContainer.dataCH7)):
            values_ch7.append(channelDataContainer.dataCH7[i])

    
        

    sock.close()

    fig, axs = plt.subplots(8, 1)
    if (len(values_ch0)>0):
        axs[0].plot(values_ch0)
        axs[0].set_title('CH0')
    if (len(values_ch1)>0):
        axs[1].plot(values_ch1)
        axs[1].set_title('CH1')
    if (len(values_ch2)>0):   # voltage channel
        axs[2].plot(values_ch2)
        axs[2].set_title('CH2')
    if (len(values_ch3)>0):  # current channel
        axs[3].plot(values_ch3)
        axs[3].set_title('CH3')
    if (len(values_ch4)>0):
        axs[4].plot(values_ch4)
        axs[4].set_title('CH4')
    if (len(values_ch5)>0):
        axs[5].plot(values_ch5)
        axs[5].set_title('CH5')
    if (len(values_ch6)>0):
        axs[6].plot(values_ch6)
        axs[6].set_title('CH6')
    if (len(values_ch7)>0):
        axs[7].plot(values_ch7)
        axs[7].set_title('CH7')
    plt.show()



        
        #data,addr = sock.recvfrom(ARRAY_SIZE*4);
        #float_array = struct.unpack(f'{ARRAY_SIZE}f',data)
      
        #socketio.emit('update_data', {'data': list(float_array)}, namespace='/test')


if __name__ == '__main__':

    start_measurement()

    udp_receiver()

    stop_measurement()


