import serial
import numpy as np
import matplotlib.pyplot as plt

ser = serial.Serial(
    port='/dev/ttyACM0',
    baudrate = 115200,
    parity = serial.PARITY_EVEN, 
    stopbits = serial.STOPBITS_ONE,
    bytesize = serial.EIGHTBITS
)

# open serial port
ser.isOpen()


# receive number of bytes 
data_signal_0 = []
data_signal_1 = []
data_signal_2 = []
data_signal_3 = []
data_signal_4 = []
data_signal_5 = []
data_signal_6 = []
data_signal_7 = []
BUFFER_LENGTH = 500
offset_filter_1 = BUFFER_LENGTH*4
offset_filter_2 = BUFFER_LENGTH*8
offset_filter_3 = BUFFER_LENGTH*12


# synchronize reception
out = ser.read(8192)
ctrl_sequence_found = False
index = 0;
while ctrl_sequence_found==False:
    
    if (out[index]==255 and out[index+1]==0 and out[index+2]==255 and out[index+3]==0 and out[index+4]==255):
        ctrl_sequence_found = True
    index = index+1
    

print(index)
if (index<8188):
    dummy = ser.read(8192-index-4)
    print("index: ", index)


    
# receive 10 pakete
for i in range(10):
    out = ser.read(8192)
    print("reception: "+str(i))
    print(out[8191])
    print(out[8190])
    print(out[8189])
    print(out[8188])
    print(out[8187])
    
    if (out[8191]==255):
        print("yeah")

    for t in range(250):
        #Filter 0
        data_signal_0.append(int.from_bytes(out[4*(2*t):4*(2*t)+4],'little',signed="True"))
        data_signal_1.append(int.from_bytes(out[4*(2*t+1):4*(2*t+1)+4],'little',signed="True"))
        #FIlter 1
        data_signal_2.append(int.from_bytes(out[offset_filter_1+4*(2*t):offset_filter_1+4*(2*t)+4],'little',signed="True"))
        data_signal_3.append(int.from_bytes(out[offset_filter_1+4*(2*t+1):offset_filter_1+4*(2*t+1)+4],'little',signed="True"))
        #FIlter 2
        data_signal_4.append(int.from_bytes(out[offset_filter_2+4*(2*t):offset_filter_2+4*(2*t)+4],'little',signed="True"))
        data_signal_5.append(int.from_bytes(out[offset_filter_2+4*(2*t+1):offset_filter_2+4*(2*t+1)+4],'little',signed="True"))
        #Filter 3
        data_signal_6.append(int.from_bytes(out[offset_filter_3+4*(2*t):offset_filter_3+4*(2*t)+4],'little',signed="True"))
        data_signal_7.append(int.from_bytes(out[offset_filter_3+4*(2*t+1):offset_filter_3+4*(2*t+1)+4],'little',signed="True"))



# show result   
fig, axs = plt.subplots(4,1)
axs[0].plot(data_signal_0, label='signal 0')
axs[0].plot(data_signal_1,  linestyle='dashed',label='signal 1')
axs[0].set_title('Filter 0')
axs[0].legend()
axs[1].plot(data_signal_2, label='signal 2')
axs[1].plot(data_signal_3,  linestyle='dashed',label='signal 3')
axs[1].set_title('Filter 1')
axs[1].legend()
axs[2].plot(data_signal_4, label='signal 4')
axs[2].plot(data_signal_5,  linestyle='dashed',label='signal 5')
axs[2].set_title('Filter 2')
axs[2].legend()
axs[3].plot(data_signal_6, label='signal 6')
axs[3].plot(data_signal_7,  linestyle='dashed',label='signal 7')
axs[3].set_title('Filter 3')
axs[3].legend()
plt.show()


ser.close()


        
   
