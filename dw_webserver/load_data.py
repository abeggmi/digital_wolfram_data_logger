
import struct
import matplotlib.pyplot as plt
import numpy as np
import scipy.signal as signal

class ChannelDataContainer():

    dataCH0 = []
    dataCH1 = []
    dataCH2 = []
    dataCH3 = []
    dataCH4 = []
    dataCH5 = []
    dataCH6 = []
    dataCH7 = []

    timestamps0 =[]
    timestamps1 =[]
    timestamps2 =[]
    timestamps3 =[]
    timestamps4 =[]
    timestamps5 =[]
    timestamps6 =[]
    timestamps7 =[]


    legalData0 = False
    legalData1 = False
    legalData2 = False
    legalData4 = False
    legalData5 = False
    legalData6 = False
    legalData7 = False

    def __init__(self):
        pass

    def checkLegality(self,diff):
        
    

        if np.all(diff==0):
            # print("All diff values lie between 250 and 255")
            legal_data=1
        else:
            # print("Not all diff values lie between 250 and 255")
            # print("Elements of diff outside the range [245, 255]:")
            out_of_range_diff = diff[(diff < 245) | (diff > 255)]
            # print(out_of_range_diff)
            legal_data=0

        return legal_data
            


    def resetBuffers(self):

        self.dataCH0 = []
        self.dataCH1 = []
        self.dataCH2 = []
        self.dataCH3 = []
        self.dataCH4 = []
        self.dataCH5 = []
        self.dataCH6 = []
        self.dataCH7 = []

        self.timestamps0 =[]
        self.timestamps1 =[]
        self.timestamps2 =[]
        self.timestamps3 =[]
        self.timestamps4 =[]
        self.timestamps5 =[]
        self.timestamps6 =[]
        self.timestamps7 =[]

        self.legalData0 = False
        self.legalData1 = False
        self.legalData2 = False
        self.legalData4 = False
        self.legalData5 = False
        self.legalData6 = False
        self.legalData7 = False



    def runParsing(self, data, num_bytes):

        self.resetBuffers()

        index = 0;
        while(index<num_bytes):
            
            # get channel number
            channel = data[index];
            index += 1;
            
            # get number of values
            nr_of_values = int.from_bytes(data[index:index+2], byteorder='little', signed=False)
            index+=2;
            
            # get timestamp
            timestamp = int.from_bytes(data[index:index+4], byteorder='little', signed=False)
            index+=4;
            
            if (channel == 0):
                self.timestamps0.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH0.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 1):
                self.timestamps1.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH1.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 2):
                self.timestamps2.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH2.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 3):
                self.timestamps3.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH3.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 4):
                self.timestamps4.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH4.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 5):
                self.timestamps5.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH5.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 6):
                self.timestamps6.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH6.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            elif (channel == 7):
                self.timestamps7.append(timestamp)
                for i in range(nr_of_values):
                    self.dataCH7.append(int.from_bytes(data[index:index+2], byteorder='little',signed='True'))
                    index+=2;
            else:
                print("Error: unknown channel number")
                break

        diff0 = np.diff(self.timestamps0)
        diff1 = np.diff(self.timestamps1)
        diff2 = np.diff(self.timestamps2)
        diff3 = np.diff(self.timestamps3)
        diff4 = np.diff(self.timestamps4)
        diff5 = np.diff(self.timestamps5)
        diff6 = np.diff(self.timestamps6)
        diff7 = np.diff(self.timestamps7)

        self.legalData0 = self.checkLegality(diff0)
        self.legalData1 = self.checkLegality(diff1)
        self.legalData2 = self.checkLegality(diff2)
        self.legalData3 = self.checkLegality(diff3)
        self.legalData4 = self.checkLegality(diff4)
        self.legalData5 = self.checkLegality(diff5)
        self.legalData6 = self.checkLegality(diff6)
        self.legalData7 = self.checkLegality(diff7)

        





def load_data(file_path):
    
    with open(file_path,"rb") as file:
     data = file.read()
     
    num_bytes = len(data)
    
    channelDataContainer = ChannelDataContainer()
    channelDataContainer.runParsing(data,num_bytes)

    
    
    voltage_values= np.float32(channelDataContainer.dataCH2)/250;#signal.decimate(voltage_values, 4)/2500
    current_values = np.float32(channelDataContainer.dataCH3)/2500#signal.decimate(current_values, 4)/2500
    
    
    if (channelDataContainer.dataCH2 and channelDataContainer.dataCH3):
        legal_data = True
    else:
        legal_data = False
   

    
    return channelDataContainer, legal_data



