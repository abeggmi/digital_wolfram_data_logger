
import struct
import matplotlib.pyplot as plt

# load current data
file_path = "./result/20240128185153_current.bin"

with open(file_path,"rb") as file:
    binary_data = file.read()
    
data_format = "h"

num_elements = len(binary_data)//struct.calcsize(data_format)

data_current = struct.unpack(f"{num_elements}{data_format}",binary_data)

# load current data
file_path = "./result/20240128185153_voltage.bin"

with open(file_path,"rb") as file:
    binary_data = file.read()
    
data_format = "h"

num_elements = len(binary_data)//struct.calcsize(data_format)

data_voltage = struct.unpack(f"{num_elements}{data_format}",binary_data)

# load timestamp data
file_path = "./result/20240128185153_timestamps.bin"

with open(file_path,"rb") as file:
    binary_data = file.read()
    
data_format = "I"

num_elements = len(binary_data)//struct.calcsize(data_format)

data_timestamps = struct.unpack(f"{num_elements}{data_format}",binary_data)


end = len(data_current)

print(data_timestamps[0:10])

fig ,ax = plt.subplots(3,1)
ax[0].plot(data_current[end//2:])
ax[0].set_title("current")
ax[1].plot(data_voltage[end//2:])
ax[1].set_title("voltage")
ax[2].plot(data_timestamps[end//2:])
ax[2].set_title("timestamps")
plt.show()
