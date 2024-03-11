from load_data import file_modified_before
from load_data import load_data_old 
from condition_tracker import ConditionTracker
from load_data import ChannelDataContainer
import numpy as np
from DW_Classes.DW_Condition_Classes import DataHandler
import matplotlib.pyplot as plt
from load_data import load_data

file_path = 'E:\\temp\\example_data\\240306101816_testAUA.bin'
target_time = '2024-02-28'

flag = file_modified_before(file_path, target_time)
print(flag)

channelDataContainer, legal_data = load_data(file_path)

voltage_data = (np.float32(channelDataContainer.dataCH2)/25000-0.5)*1000/4.24
current_data = -np.float32(channelDataContainer.dataCH3)/25000*512.8

plt.figure()
plt.plot(voltage_data)
plt.plot(current_data)
plt.show()



nr_of_data_points = 1000

nr_of_pakets = len(voltage_data)//nr_of_data_points

conditionFinder =DataHandler()
conditionTracker = ConditionTracker()

for emit_index in range(nr_of_pakets):
    offset = emit_index*nr_of_data_points
    condition = conditionFinder.run(voltage_data[offset:offset+1000],current_data[offset:offset+1000])
    
    
    conditionTracker.add_condition(condition)
    flag = conditionTracker.check_condition_changed()
    print("condition for time: ", emit_index*0.025, " : ", condition)
    if (flag):
       
        print("condition for time: ", emit_index*0.025, " : ", condition)
    
    
    
    



