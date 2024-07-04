
import matplotlib.pyplot as plt
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.load_data import load_data
from DW_Controller.logger_config import LoggerConfig
import time
from DW_Model.dw_model import DWModel
import toml
import numpy as np
import time

# parameters
replay_speed = 5    # 1: real time, 2: double speed, 0.5: half speed
delay = 0.025/replay_speed
mode =0             # 0: normal, 1: orbital
# load data
file_path = '/home/isc/temp/240704113133_.bin'

start = time.time()
channelDataContainer,legal_data=load_data(file_path)
stop = time.time()
print(stop-start)
print("legality: ", channelDataContainer.checkLegality())


# laod configuration
with open("config_orbital.toml", 'r') as f:
    config = toml.load(f)
        
# create logger config
loggerConfig = LoggerConfig(config)
for ch in loggerConfig.channels:
    print(ch.channel_index)

# create model object
dummy_config = {}
model = DWModel(dummy_config)


print(len(channelDataContainer.channels[2].data)//1000)

# scale data according to config
ch = loggerConfig.channels[2]
voltage_data= np.float32(channelDataContainer.channels[2].data)*ch.scale+ch.offset
ch = loggerConfig.channels[3]
current_data =np.float32(channelDataContainer.channels[3].data)*ch.scale+ch.offset
ch = loggerConfig.channels[15]
tacho_data = np.float32(channelDataContainer.channels[15].data)*ch.scale+ch.offset
ch = loggerConfig.channels[11]
motor_voltage = np.float32(channelDataContainer.channels[11].data)*ch.scale+ch.offset
ch = loggerConfig.channels[12]
motor_current = np.float32(channelDataContainer.channels[12].data)*ch.scale+ch.offset
ch = loggerConfig.channels[9]
endswitch = np.float32(channelDataContainer.channels[9].data)*ch.scale+ch.offset

# ensures that orbital mode is only executed when data is available
if (len(endswitch)==0):
    endswitch=None
if (len(motor_voltage)==0):
    motor_voltage=None
if (len(motor_current)==0):
    motor_current=None
if (len(tacho_data)==0):
    tacho_data=None




fig = plt.figure()
plt.plot(voltage_data)
plt.title("Voltage Data")


fig = plt.figure()
plt.plot(current_data)
plt.title("Current Data")

if (tacho_data is not None):
    fig = plt.figure()
    plt.plot(tacho_data)
    plt.title("Tacho Data")

plt.show()


nr_of_chuncks = len(channelDataContainer.channels[2].data)//1000

for i in range(nr_of_chuncks):
    
    # evaluate Data
    if (mode==1):
        condition_dict = model.evaluateData(voltage_data[i*1000:(i+1)*1000],current_data[i*1000:(i+1)*1000],motor_voltage[i*1000:(i+1)*1000], endswitch[i*10:(i+1)*10],tacho_data[i*10:(i+1)*10] )
    elif(mode==0):
        condition_dict = model.evaluateData(voltage_data[i*1000:(i+1)*1000],current_data[i*1000:(i+1)*1000])
    # print(condition_dict)
    
    # do something with condition_dict
    time.sleep(delay)
    
print("Hello world")

# get channel fas
print("channel fs: ", channelDataContainer.getChannelFs())

# evaluate oxygen sensor --> channel 28
nr_of_oxygen_values = len(channelDataContainer.channels[28].data)//2;

oxygen_values = np.zeros(nr_of_oxygen_values,dtype=np.uint32)

for i in range(nr_of_oxygen_values):
    upper = channelDataContainer.channels[28].data[2*i]&0xFFFF;
    lower = channelDataContainer.channels[28].data[2*i+1]&0xFFFF;
    
    combined_uint32 = (upper<<16)|lower;
    oxygen_values[i]=combined_uint32;
  
max_timestamp = 0;   

for i in range(29):
    
    if (len(channelDataContainer.channels[i].timestamps)>0):
        if (channelDataContainer.channels[i].timestamps[0]>max_timestamp):
            max_timestamp = channelDataContainer.channels[i].timestamps[0];
        print(f"timestamp 0 for ch{i}: {channelDataContainer.channels[i].timestamps[0]}")


channelDataContainer.syncChannels()

                
for i in range(29):
    
    if (len(channelDataContainer.channels[i].timestamps)>0):
        if (channelDataContainer.channels[i].timestamps[0]>max_timestamp):
            max_timestamp = channelDataContainer.channels[i].timestamps[0];
        print(f"timestamp 0 for ch{i}: {channelDataContainer.channels[i].timestamps[0]}")
                

                
            
            
            
            