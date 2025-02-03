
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
import cProfile
import pstats
from io import StringIO
import json
import line_profiler

log_file_path = "output_log.txt"
sys.stdout = open(log_file_path, 'w')

# parameters
replay_speed = 1    # 1: real time, 2: double speed, 0.5: half speed
delay = 0.025/replay_speed
mode =0            # 0: normal, 1: orbital
# load data
#file_path = r'C:/Daten/DigitalWolfram/TestData/Sequencing/MultipleSection/240823165720_Weirdo.bin'
#file_path = r'C:/Daten/DigitalWolfram/TestData/Sequencing/MultipleSection/Measurements/241128105508_30sec_0.5Hz 1.bin'   #HF
#file_path = r'C:/Daten/DigitalWolfram/TestData/Sequencing/MultipleSection/Measurements/241011134854_111024_01_01.bin'   #HF
file_path = r'C:/Daten/DigitalWolfram/TestData/Messungen_11.10/Messungen_11.10/250131142947_Non_Puls_Test_1.bin' 
#file_path = r'C:/Daten/DigitalWolfram/TestData/Messungen_11.10/Messungen_11.10/241011142925_111024_03_03.bin' 
#file_path = r'C:/Daten/DigitalWolfram/TestData/Sequencing/MultipleSection/Measurements/241011150048_111024_03_04.bin'   #TS


start = time.time()
channelDataContainer,legal_data=load_data(file_path)
stop = time.time()
#print(stop-start)
print("legality: ", channelDataContainer.checkLegality())


# laod configuration
with open("config.toml", 'r') as f:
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
voltage_data=voltage_data[0:2000000]
ch = loggerConfig.channels[3]
current_data =np.abs(np.float32(channelDataContainer.channels[3].data)*ch.scale+ch.offset)
current_data=current_data[0:2000000]
ch = loggerConfig.channels[4]
toothrack_data =np.abs(np.float32(channelDataContainer.channels[4].data))
toothrack_data=toothrack_data[0:20000]
ch = loggerConfig.channels[7]
z_axis_data =np.abs(np.abs(np.float32(channelDataContainer.channels[7].data)*ch.scale)-ch.offset)
z_axis_data=z_axis_data[0:20000]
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

""" # Plot Voltage Data
plt.figure()
plt.plot(time_data, voltage_data)
plt.title("Voltage Data")
plt.xlabel("Time (s)")
#plt.xlim(20,25)
plt.ylabel("Voltage")
plt.grid()
plt.ion()  # Enable interactive mode

 """
# Plot Current Data
plt.figure()
plt.plot(time_data, current_data)
plt.plot(time_data, voltage_data)
plt.title("Current Data")
plt.xlabel("Time (s)")
#plt.xlim(15,)
plt.ylabel("Current")
plt.grid()


plt.show(block=True) 

#nr_of_chunks2 = len(channelDataContainer.channels[2].data)//1000
#nr_of_chunks = len(channelDataContainer.channels[4].data)//10
nr_of_chunks = len(current_data)//1000
print(nr_of_chunks)








def run_model_analysis(number_of_repeats, model, voltage_data, current_data,toothrack_data, z_axis_data, motor_voltage, endswitch, tacho_data, nr_of_chunks, reset_after_each_run=False):
    for iteration_num in range(number_of_repeats):
        print(f"=========================================")
        print(f"Run {iteration_num + 1}:")
        print(f"=========================================")
        #stats_dict_before = model.dw_algorithm.get_stats_dict()
        stats_dict_before = model.dw_stats.ocal_list
        print('OCAL:', stats_dict_before)
        # Initialize a variable to store the previous condition_dict
        previous_condition_dict = None

        for i in range(nr_of_chunks):
            # Evaluate data
            #start_time = time.time()
            if mode == 1:
                condition_dict = model.evaluateData(voltage_data[i*1000:(i+1)*1000], 
                                                    current_data[i*1000:(i+1)*1000],
                                                    motor_voltage[i*1000:(i+1)*1000], 
                                                    endswitch[i*10:(i+1)*10], 
                                                    tacho_data[i*10:(i+1)*10])
            elif mode == 0:
                condition_dict = model.evaluateData(voltage_data[i*1000:(i+1)*1000],
                                                    current_data[i*1000:(i+1)*1000],
                                                    toothrack_data[i*10:(i+1)*10],
                                                    z_axis_data[i*10:(i+1)*10])
                                                                   
            #end_time = time.time()
            #elapsed_time = end_time - start_time
            #print('ProcessTime:',elapsed_time )
            # Check for changes in the condition_dict
            if previous_condition_dict is None:
                previous_condition_dict = condition_dict.copy()
                print(f"Time {i*0.025}: {condition_dict}")
            else:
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

        # Reset model after each run if the option is selected
        if reset_after_each_run:
            model.reset()

    # Reset model at the very end, after all iterations, if not reset after each run
    if not reset_after_each_run:
        model.reset()


# Set the number of repeats and whether to reset after each run
number_of_repeats = 1
reset_after_each_run = True  # Set to True if you want to reset after each run

# Run the analysis once for all repetitions
run_model_analysis(number_of_repeats, model, voltage_data, current_data,toothrack_data, z_axis_data, motor_voltage, endswitch, tacho_data, nr_of_chunks, reset_after_each_run)


def profile_run_model_analysis():
    """Profile the execution of run_model_analysis() and analyze its performance."""
    
    profiler = cProfile.Profile()
    profiler.enable()  # Start profiling

    # --- Run the function you want to profile ---
    run_model_analysis(
        number_of_repeats, 
        model, 
        voltage_data, 
        current_data, 
        toothrack_data, 
        z_axis_data, 
        motor_voltage, 
        endswitch, 
        tacho_data, 
        nr_of_chunks, 
        reset_after_each_run
    )
    # --- End of function call ---

    profiler.disable()  # Stop profiling

    # Create a stats object
    s = StringIO()
    ps = pstats.Stats(profiler, stream=s)

    # Analyze the performance using different metrics
    ps.strip_dirs().sort_stats('cumulative').print_stats(20)  # Top 20 cumulative time functions
    print("\n--- Top 20 Most Expensive Function Calls (Cumulative) ---")
    print(s.getvalue())

    ps.strip_dirs().sort_stats('time').print_stats(20)  # Top 20 by execution time
    print("\n--- Top 20 Most Time-Consuming Functions ---")
    print(s.getvalue())

    # Save profiling results for visualization
    profiler.dump_stats("output.prof")
    print("\nSaved profiling results to 'output.prof'. You can visualize them using:")
    print("  snakeviz output.prof  (for an interactive graph)")
    print("  gprof2dot -f pstats output.prof | dot -Tpng -o profile.png  (for a call graph)")

# Run profiling when executing main_dani.py
if __name__ == "__main__":
    profile_run_model_analysis()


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


            
sys.stdout.close()