import sys
import os
sys.path.insert(0, os.path.abspath('./'))  # import root location at caller path
import matplotlib.pyplot as plt
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.load_data import load_data
from DW_Controller.logger_config import LoggerConfig
import time
from dw_webserver.DW_Model.dw_session_controller import DWSessionController
import toml
import numpy as np
import time
import json


# parameters
replay_speed = 1    # 1: real time, 2: double speed, 0.5: half speed
delay = 0.025/replay_speed
mode =0            # 0: normal, 1: orbital
# load data
file_path = r'C:/Daten/DigitalWolfram/TestData/Sequencing/MultipleSection/Measurements/241011150048_111024_03_04.bin'
#file_path = r'E:\DW Data 090724\240706084505_090724-3.bin'


start = time.time()
channelDataContainer,legal_data=load_data(file_path)
stop = time.time()
#print(stop-start)
print("legality: ", channelDataContainer.checkLegality())


# laod configuration
with open("config/config.toml", 'r') as f:
    config = toml.load(f)
     
# create logger config
loggerConfig = LoggerConfig(config)
#for ch in loggerConfig.channels:
#    print(ch.channel_index)

# create model object
dummy_config = {}
model = DWSessionController(dummy_config, {})


print(len(channelDataContainer.channels[2].data)//1000)

# scale data according to config
ch = loggerConfig.channels[2]
voltage_data= np.float32(channelDataContainer.channels[2].data)*ch.scale+ch.offset
#voltage_data=voltage_data[0:22000000]
ch = loggerConfig.channels[3]
current_data =np.abs(np.float32(channelDataContainer.channels[3].data)*ch.scale+ch.offset)
#current_data=current_data[0:22000000]
ch = loggerConfig.channels[4]
toothrack_data =np.abs(np.float32(channelDataContainer.channels[4].data))
#toothrack_data=toothrack_data[0:220000]
ch = loggerConfig.channels[7]
z_axis_data =np.abs(np.abs(np.float32(channelDataContainer.channels[7].data)*ch.scale)-ch.offset)
#z_axis_data=z_axis_data[0:220000]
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

                
time_data = np.arange(len(voltage_data)) * (25 / 1000000)  # Convert to seconds                
time_data2 = np.arange(len(z_axis_data)) * (25 / 10000)  # Convert to seconds

# Plot Voltage Data
"""plt.figure()
plt.plot(time_data, voltage_data)
plt.title("Voltage Data")
plt.xlabel("Time (s)")
plt.ylabel("Voltage")
plt.grid()
plt.ion()  # Enable interactive mode


# Plot Current Data
plt.figure()
plt.plot(time_data, current_data)
plt.title("Current Data")
plt.xlabel("Time (s)")
plt.ylabel("Current")
plt.grid()

plt.figure()
plt.plot(time_data2, z_axis_data)
plt.title("Current Data")
plt.xlabel("Time (s)")
plt.ylabel("Current")
plt.ylim(4,30)
plt.grid()


plt.show(block=True)
 """
#nr_of_chunks2 = len(channelDataContainer.channels[2].data)//1000
#nr_of_chunks = len(channelDataContainer.channels[4].data)//10
nr_of_chunks = len(current_data)//1000
print(nr_of_chunks)

def run_model_analysis(number_of_repeats, model, voltage_data, current_data, toothrack_data, z_axis_data, motor_voltage, endswitch, tacho_data, nr_of_chunks, reset_after_each_run=False):
    # List to store structured condition_dicts for saving
    structured_condition_dicts = []

    for iteration_num in range(number_of_repeats):

        for i in range(nr_of_chunks):
            # Evaluate data for this chunk
            condition_dict = model.evaluateData(
                voltage_data[i*1000:(i+1)*1000],
                current_data[i*1000:(i+1)*1000],
                toothrack_data[i*10:(i+1)*10],
                z_axis_data[i*10:(i+1)*10]
            )
            # Structure the condition_dict by pooling relevant keys
            structured_dict = {
                "Arc_start": {
                    "ASA": condition_dict["ASA"],
                    "AON": condition_dict["AON"],
                    "ASM": condition_dict["ASM"],
                    "AST": condition_dict["AST"],
                    "ASF": condition_dict["ASF"],
                    "ASQ": condition_dict["ASQ"]
                },
                "Arc_stability": {
                    "ASL": condition_dict["ASL"],
                    "AUA": condition_dict["AUA"]
                },
                "Gas_coverage": {
                    "GCI": condition_dict["GCI"],
                    "TUR": condition_dict["TUR"],
                    "GFR": condition_dict["GFR"]
                },
                "Weld_mode": {
                    "IMO": condition_dict["IMO"],
                    "POL": condition_dict["POL"],
                    "POL": condition_dict["POL"]
                },
                "Weld_stats": {
                    "PV1": condition_dict["PV1"],
                    "PV2": condition_dict["PV2"],
                    "PI1": condition_dict["PI1"],
                    "PI2": condition_dict["PI2"],
                    "PT1": condition_dict["PT1"],
                    "PT2": condition_dict["PT2"]
                }
            }

            # Append the structured dictionary for each chunk
            structured_condition_dicts.append(structured_dict)

            # Optional: Print the structured dictionary for debugging
            #print(f"Time {i * 0.025}: {structured_dict}")

        # Reset model after each run if specified
        if reset_after_each_run:
            model.reset()

    # Reset model at the very end if not reset after each run
    if not reset_after_each_run:
        model.reset()

    # Save structured condition_dicts as JSON
    with open("condition_dict_reference_1run.json", "w") as file:
        json.dump(structured_condition_dicts, file, indent=4)
    print("Structured condition dictionaries saved to condition_dict_reference.json")


# Set the number of repeats and whether to reset after each run
number_of_repeats = 1
reset_after_each_run = True  # Set to True if you want to reset after each run

# Run the analysis once for all repetitions
run_model_analysis(number_of_repeats, model, voltage_data, current_data,toothrack_data, z_axis_data, motor_voltage, endswitch, tacho_data, nr_of_chunks, reset_after_each_run)

rolling_means = model.get_rolling_mean()

# Assuming rolling_means is an iterable (e.g., list or numpy array)
""" plt.figure()
plt.plot(rolling_means)
plt.title("Rolling Means Over Time")
plt.xlabel("Time")
plt.ylabel("Rolling Mean")
plt.grid()
plt.show() """

# evaluate oxygen sensor --> channel 28
""" nr_of_oxygen_values = len(channelDataContainer.channels[28].data)//2;

oxygen_values = np.zeros(nr_of_oxygen_values,dtype=np.uint32)

for i in range(nr_of_oxygen_values):
    upper = channelDataContainer.channels[28].data[2*i]&0xFFFF;
    lower = channelDataContainer.channels[28].data[2*i+1]&0xFFFF;
    
    combined_uint32 = (upper<<16)|lower;
    oxygen_values[i]=combined_uint32; """
  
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

