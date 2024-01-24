import serial
import numpy as np
import os
import matplotlib.pyplot as plt
import scipy.io
import datetime

def checkControlSequence(buffer):
    if (buffer[len(buffer)-1]==255 and buffer[len(buffer)-2]==0 and buffer[len(buffer)-3]==255 and buffer[len(buffer)-4]==0 and buffer[len(buffer)-5]==255):
        return True
    else: 
        return False

def getVoltageData(calibration_path, channel_nr, data_signal, dtype):
    calibration_data = scipy.io.loadmat(calibration_path+'calib_'+str(channel_nr)+'.mat')

    m = calibration_data['slope'][0][0]
    b = calibration_data['intercept'][0][0]
    shift = calibration_data['shift'][0][0]

    # apply calibration
    if (dtype=="int32"):
        time = np.linspace(0, len(data_signal)/fs, len(data_signal))
        data_signal_voltage = np.array(data_signal>>(shift+3))*m+b  # shift 3 is hardcoded since these bits reflect the channel nr
    if (dtype=="int16"):
        time = np.linspace(0, len(data_signal)/fs, len(data_signal))
        data_signal_voltage = np.array(data_signal)*m+b
        
    return time, data_signal_voltage

# stream time
stream_time = 5 # in seconds

# save result
save_result = False

# specify result folder
result_folder = "./stream_data/"

# show result
show_result = False

# calibration path
calibration_path = "./calibration_ch_23_40kHz/"

# dtype of reception
dtype = "int16"

# parameters from Firmware
BUFFER_LENGTH = 1000
HEADER_LENGTH = 24
if (dtype=="int16"):
    BUFFER_LENGTH_USB = BUFFER_LENGTH*2*2+HEADER_LENGTH
if (dtype=="int32"):
    BUFFER_LENGTH_USB = BUFFER_LENGTH*4*2+HEADER_LENGTH
    
    
fs = 40000 # sampling frequency in Hz
time_per_packet = BUFFER_LENGTH/(fs) # in seconds : 2* fs since there are two channels done sequentially
nr_of_packets = 4 #int(stream_time/time_per_packet)
print(nr_of_packets)
print(time_per_packet)


# for each DFSDM channel create data container (list)
data_signal_0 = []
data_signal_1 = []
data_signal_2 = []
data_signal_3 = []
data_signal_4 = []
data_signal_5 = []
data_signal_6 = []
data_signal_7 = []

# open serial port (COM might be adjusted)
ser = serial.Serial(
     port='/dev/ttyACM0',
    baudrate=115200,
    parity=serial.PARITY_EVEN,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS
)

# open serial port
ser.isOpen()

BUFFER_LENGTH_USB =512

# synchronize reception according to control sequence 0xFF 0x00 0xFF 0x00 0xFF
out = ser.read(BUFFER_LENGTH_USB)
ctrl_sequence_found = False
index = 0;
while ctrl_sequence_found==False:
    
    if (out[index]==255 and out[index+1]==0 and out[index+2]==255 and out[index+3]==0 and out[index+4]==255):
        ctrl_sequence_found = True
        print("success")
    index = index+1
    
print(out[index-1:index+4])
    
if (index<BUFFER_LENGTH_USB-4):
    dummy = ser.read(BUFFER_LENGTH_USB-index-4)
    print("index: ", index)
    

timestamps = []
channel_nrs = []
success_nr = 0
for i in range(110):
    out = ser.read(BUFFER_LENGTH_USB)
    if (checkControlSequence(out)==True):
        print('success')
        success_nr+=1
    print('==============================================================')
    print(out[len(out)-8:])
    print('===============================================================')
    
    
print("success_nr: ", success_nr)




# receive nr of packets
# for i in range(nr_of_packets):
#     out = ser.read(BUFFER_LENGTH_USB)
#     print("reception: "+str(i))
#     if (checkControlSequence(out)==False):
#         print("Control sequence not found")
#         print(out[len(out)-5:len(out)])
#         continue
        
    
    
#     timestamps.append(int.from_bytes(out[BUFFER_LENGTH_USB-9:BUFFER_LENGTH_USB-5], 'little', signed=False))
    
    
#     for t in range(0):#1000
#         #Filter 0
#         if (dtype=="int16"):
#             data_signal_2.append(int.from_bytes(out[2*t:2*t+2],'little',signed="True"))
#             offset_3 = 2*BUFFER_LENGTH;
#             data_signal_3.append(int.from_bytes(out[offset_3+2*t:offset_3+2*t+2],'little',signed="True"))
#         if (dtype=="int32"):
#             data_signal_2.append(int.from_bytes(out[4*t:4*t+4],'little',signed="True"))
#             offset_3 = 4*BUFFER_LENGTH;
#             data_signal_3.append(int.from_bytes(out[offset_3+4*t:offset_3+4*t+4],'little',signed="True"))
  
        

# # import calibration parameters for each channel
# if (len(data_signal_0)>0):
#     _ , data_signal_0_voltage = getVoltageData(calibration_path, 0,data_signal_0,dtype)
    
# if (len(data_signal_1)>0):
#     time , data_signal_1_voltage = getVoltageData(calibration_path, 1,data_signal_1,dtype)
    
# if (len(data_signal_2)>0):
#     time , data_signal_2_voltage = getVoltageData(calibration_path, 2,data_signal_2,dtype)
    
# if (len(data_signal_3)>0):
#     _ , data_signal_3_voltage = getVoltageData(calibration_path, 3,data_signal_3,dtype)

# if (len(data_signal_4)>0):
#     _, data_signal_4_voltage = getVoltageData(calibration_path, 4,data_signal_4,dtype)
       

# # show result if required
# if (show_result==True):
    
#     plt.figure()
#     plt.xlabel('time [s]')
#     plt.ylabel('voltage [V]')
#     plt.title('Streaming Data')
#     plt.grid()

#     plt.plot(time,20*np.log10(abs(data_signal_2_voltage)), label='data_signal_2')
#     plt.plot(time,20*np.log10(abs(data_signal_3_voltage)), label='data_signal_3',linestyle='--')

#     plt.legend()

    
#     plt.figure()
#     plt.xlabel('time [s]')
#     plt.ylabel('value [digits]')
#     plt.title('Streaming Data Digits')
#     plt.grid()

#     plt.plot(time,data_signal_2, label='data_signal_2')
#     plt.plot(time,data_signal_3, label='data_signal_3',linestyle='--')

#     plt.legend()
#     plt.show()
    
#     fig = plt.figure()
#     plt.plot(timestamps)
#     plt.show()
    
#     print('length accordingt to timestamps: ',timestamps[len(timestamps)-1]-timestamps[0])    
#     print('timestamp interval: ',timestamps[int(len(timestamps)/2)]-timestamps[int(len(timestamps)/2)-1])
    



# # if save_result is True, save data to .mat file in result folder
# if (save_result==True):
#     if not os.path.exists(result_folder):
#         os.makedirs(result_folder)
#     data = {}
#     # data['data_signal_0'] = data_signal_0
#     # data['data_signal_1'] = data_signal_1
#     data['data_signal_2'] = data_signal_2_voltage
#     data['data_signal_3'] = data_signal_3_voltage
#     # data['data_signal_4'] = data_signal_4
#     # data['data_signal_5'] = data_signal_5
#     # data['data_signal_6'] = data_signal_6
#     # data['data_signal_7'] = data_signal_7
#     data['data_signal_2_digits'] = data_signal_2
#     data['data_signal_3_digits'] = data_signal_3
#     data['fs'] = fs
#     data['stream_time'] = stream_time
    
#     timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
#     filename = f"stream_data_{timestamp}.mat"
    
#     scipy.io.savemat(os.path.join(result_folder, filename), data)

    
print(nr_of_packets)
print(time_per_packet)

ser.close()



