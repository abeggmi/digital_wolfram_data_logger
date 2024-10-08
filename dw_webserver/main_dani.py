
import matplotlib.pyplot as plt
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.load_data import load_data
from DW_Controller.logger_config import LoggerConfig
import time
from DW_Model.dw_model import DWModel
import toml
import numpy as np
import time
import sys

#log_file_path = "output_log.txt"
#sys.stdout = open(log_file_path, 'w')

# parameters
replay_speed = 5    # 1: real time, 2: double speed, 0.5: half speed
delay = 0.025/replay_speed
mode =1            # 0: normal, 1: orbital
# load data
file_path = r'C:/Daten/DigitalWolfram/TestData/Sequencing/MultipleSection/240823165720_Weirdo.bin'

start = time.time()
channelDataContainer,legal_data=load_data(file_path)
stop = time.time()
#print(stop-start)
print("legality: ", channelDataContainer.checkLegality())


# laod configuration
with open("config_orbital.toml", 'r') as f:
    config = toml.load(f)
     
# create logger config
loggerConfig = LoggerConfig(config)
#for ch in loggerConfig.channels:
#    print(ch.channel_index)

# create model object
dummy_config = {}
model = DWModel(dummy_config)


print(len(channelDataContainer.channels[2].data)//1000)

# scale data according to config
ch = loggerConfig.channels[2]
voltage_data= np.float32(channelDataContainer.channels[2].data)*ch.scale+ch.offset
ch = loggerConfig.channels[3]
current_data =-np.float32(channelDataContainer.channels[3].data)*ch.scale+ch.offset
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




""" fig = plt.figure()
plt.plot(voltage_data)
plt.title("Voltage Data")


fig = plt.figure()
plt.plot(current_data)
plt.title("Current Data")

if (tacho_data is not None):
    fig = plt.figure()
    plt.plot(tacho_data)
    plt.title("Tacho Data")

plt.show() """


nr_of_chunks = len(channelDataContainer.channels[2].data)//1000
def run_model_analysis(iteration_num, model, voltage_data, current_data, motor_voltage, endswitch, tacho_data, nr_of_chunks):
    print(f"=========================================")
    print(f"Run {iteration_num + 1}:")
    print(f"=========================================")

    # Reset model for each run
    model.reset()

    # Initialize a variable to store the previous condition_dict
    previous_condition_dict = None

    for i in range(nr_of_chunks):
        # Evaluate data
        if mode == 1:
            condition_dict = model.evaluateData(voltage_data[i*1000:(i+1)*1000], 
                                                current_data[i*1000:(i+1)*1000], 
                                                motor_voltage[i*1000:(i+1)*1000], 
                                                endswitch[i*10:(i+1)*10], 
                                                tacho_data[i*10:(i+1)*10])
        elif mode == 0:
            condition_dict = model.evaluateData(voltage_data[i*1000:(i+1)*1000], 
                                                current_data[i*1000:(i+1)*1000])
        
        # Check for changes in the condition_dict
        if previous_condition_dict is None:
            previous_condition_dict = condition_dict.copy()
            print(f"Time {i*0.025}: {condition_dict}")
        else:
            # Check for changes in the condition_dict
            tag_changed = False
            for key in condition_dict:
                # Ensure the key exists in both dictionaries before comparing
                if key in previous_condition_dict and condition_dict[key] != previous_condition_dict[key]:
                    tag_changed = True

            # If any tag changed, print the chunk number and condition_dict
            if tag_changed:
                print(f"Time {i*0.025}: {condition_dict}")

            # Update the previous_condition_dict after the comparison
            previous_condition_dict = condition_dict.copy()

# Ask the user how many times to run the analysis (or set manually)
number_of_repeats = 3  # Or use input()

# Run the analysis the specified number of times
for iteration_num in range(number_of_repeats):
    run_model_analysis(iteration_num, model, voltage_data, current_data, motor_voltage, endswitch, tacho_data, nr_of_chunks)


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
        #print(f"timestamp 0 for ch{i}: {channelDataContainer.channels[i].timestamps[0]}")


channelDataContainer.syncChannels()

                
for i in range(29):
    
    if (len(channelDataContainer.channels[i].timestamps)>0):
        if (channelDataContainer.channels[i].timestamps[0]>max_timestamp):
            max_timestamp = channelDataContainer.channels[i].timestamps[0];
        #print(f"timestamp 0 for ch{i}: {channelDataContainer.channels[i].timestamps[0]}")
                

                
            
            
            
#sys.stdout.close()