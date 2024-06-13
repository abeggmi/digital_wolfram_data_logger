
import matplotlib.pyplot as plt
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.load_data import load_data
import time


file_path = r"E:\temp\example_data\240516182619_Weld 1.bin"
start = time.time()
# channelDataContainer, legal_data = load_data(file_path)
# start = time.time()
# channelDataContainer1,legal_data1=load_data(file_path,0)    
# stop = time.time()
# print("Time New Load: ", (stop-start))
# print("legal data 1: ", legal_data1)
start = time.time()
channelDataContainer2,legal_data2=load_data(file_path,1)
stop = time.time()
print("Time Old Load: ", (stop-start))
print("legal data 2: ", legal_data2)

# for i in range(0, len(channelDataContainer1.channels)):
#     if (channelDataContainer1.channels[i].data==channelDataContainer2.channels[i].data):
#         print("Channel Correct: ", i)
#     else:
#         print("Channel Wrong: ", i)
    


fig = plt.figure()
# plt.plot(channelDataContainer1.channels[2].data)
plt.plot(channelDataContainer2.channels[2].data, linestyle='dashed')
plt.show()
