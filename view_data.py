
import struct
import matplotlib.pyplot as plt
import numpy as np
# load data
file_path = "/home/isc/temp/240208142927_voltage.bin"

with open(file_path,"rb") as file:
     binary_data = file.read()
     
num_elements = len(binary_data)//8

timestamps = np.zeros(num_elements)
voltage_values = np.zeros(num_elements)
current_values = np.zeros(num_elements)
diff = np.zeros(num_elements)
time = np.linspace(0,len(timestamps), len(timestamps), endpoint=True)*1/40e3
     

for i in range(num_elements):
    # first four bytes is timestamp
    timestamps[i]=struct.unpack("I",binary_data[8*i:8*i+4])[0]
    voltage_values[i]=struct.unpack("h",binary_data[8*i+4:8*i+6])[0]
    current_values[i]=struct.unpack("h",binary_data[8*i+6:8*i+8])[0]
    if (i>0):
        diff[i-1] = timestamps[i]-timestamps[i-1]

print("max diff in timestamps: ", np.max(diff[0:200000]))

fig,ax = plt.subplots(3,1)
ax[0].plot(time, voltage_values, label='voltage')
ax[0].set_title('voltage')
ax[1].plot(time, current_values, label='current')
ax[1].set_title('current')
ax[2].plot(time, timestamps, label='timestamps')
ax[2].set_title('timestamps')

plt.show()



# with open(file_path,"rb") as file:
#     binary_data = file.read()
    
# data_format = "h" # corresponds to int16_t
# data_format_uint32 = "I" # correponsd to uint32_t



# num_elements = len(binary_data)//4
# print("num_elements timestamps ", num_elements)  

# timestamps = np.zeros(num_elements)
# current_values=np.zeros(num_elements)
# voltage_values = np.zeros(num_elements)

# data = struct.unpack(f"{num_elements}{data_format_uint32}",binary_data)
# diff = np.diff(data)
# print("max diff ", np.max(diff))

# fig = plt.figure()
# plt.plot(data)
# plt.title('timestamps')

# # current
# print("CURRENT")
# with open(file_path_current,"rb") as file:
#     binary_data = file.read()
    
# num_elements = len(binary_data)//2
# data = struct.unpack(f"{num_elements}{data_format}",binary_data)

# time = np.linspace(0,len(data), len(data), endpoint=True)*1/40e3
# print(len(time))
# print(time[0:10])
# print(len(data))

# fig = plt.figure()
# plt.plot(time, data)
# plt.title('current values')



# print("num_elements current ", num_elements)   

# #voltage 
# print("VOLTAGE")

# with open(file_path_voltage,"rb") as file:
#     binary_data = file.read()
    
# num_elements = len(binary_data)//2
# data = struct.unpack(f"{num_elements}{data_format}",binary_data)

# time = np.linspace(0,len(data), len(data), endpoint=True)*1/40e3
# print(len(time))
# print(time[0:10])
# print(len(data))

# fig = plt.figure()
# plt.plot(time, data)
# plt.title('voltage values')
# plt.show()


# print("num_elements current ", num_elements)   


#

# fig = plt.figure()
# plt.plot(timestamps)
# plt.show()







