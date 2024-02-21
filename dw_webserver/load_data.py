
import struct
import matplotlib.pyplot as plt
import numpy as np
import scipy.signal as signal

def load_data(file_path):
    
    with open(file_path,"rb") as file:
     binary_data = file.read()
     
    num_elements = len(binary_data)//8

    timestamps = np.zeros(num_elements)
    voltage_values = np.zeros(num_elements)
    current_values = np.zeros(num_elements)
    diff = np.zeros(num_elements)
    time = np.linspace(0,len(timestamps), len(timestamps), endpoint=True)*1/40e3
    diff[0]=250;

    for i in range(num_elements):
        # first four bytes is timestamp
        timestamps[i]=struct.unpack("I",binary_data[8*i:8*i+4])[0]
        voltage_values[i]=struct.unpack("h",binary_data[8*i+4:8*i+6])[0]
        current_values[i]=struct.unpack("h",binary_data[8*i+6:8*i+8])[0]
        if (i>0):
            diff[i-1] = timestamps[i]-timestamps[i-1]
    
    
    if np.all(((diff >= 245) & (diff <= 255))|(diff==0)):
        # print("All diff values lie between 250 and 255")
        legal_data=1
    else:
        # print("Not all diff values lie between 250 and 255")
        # print("Elements of diff outside the range [245, 255]:")
        out_of_range_diff = diff[(diff < 245) | (diff > 255)]
        # print(out_of_range_diff)
        legal_data=0

    # print("max diff in timestamps: ", np.max(diff[0:200000]))
    
    voltage_values= voltage_values/250;#signal.decimate(voltage_values, 4)/2500
    current_values = current_values/2500#signal.decimate(current_values, 4)/2500
    
    

   
    
    return voltage_values, current_values, legal_data