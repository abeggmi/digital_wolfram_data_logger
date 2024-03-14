
import struct
import matplotlib.pyplot as plt
import numpy as np
import scipy.signal as signal
import time
import os
import platform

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

    def checkLegalityOfCH(self, diff):
        
        legal_data = 0;

        if np.all(diff[(diff < 245) | (diff > 255) | (diff==0)] ):
            # print("All diff values lie between 250 and 255")
            legal_data=1
        else:
            print("Not all diff values lie between 250 and 255")
            # print("Elements of diff outside the range [245, 255]:")
            out_of_range_diff = diff[(diff < 245) | (diff > 255)]
            print(out_of_range_diff)
            legal_data=0

        return legal_data
            
    def checkLegality(self):
        self.legalData0 = 1;
        self.legalData1 = 1;
        self.legalData2 = 1;
        self.legalData3 = 1;
        self.legalData4 = 1;
        self.legalData5 = 1;
        self.legalData6 = 1;
        self.legalData7 = 1;
        
        if (len(self.timestamps0) > 0):
            diff = np.diff(self.timestamps0)
            self.legalData0 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps1) > 0):
            diff = np.diff(self.timestamps1)
            self.legalData1 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps2) > 0):
            diff = np.diff(self.timestamps2)
            self.legalData2 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps3) > 0):
            diff = np.diff(self.timestamps3)
            self.legalData3 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps4) > 0):
            diff = np.diff(self.timestamps4)
            self.legalData4 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps5) > 0):
            diff = np.diff(self.timestamps5)
            self.legalData5 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps6) > 0): 
            diff = np.diff(self.timestamps6)
            self.legalData6 = self.checkLegalityOfCH(diff)
        
        if (len(self.timestamps7) > 0): 
            diff = np.diff(self.timestamps7)
            self.legalData7 = self.checkLegalityOfCH(diff)
            
        return self.legalData0 and self.legalData1 and self.legalData2 and self.legalData3 and self.legalData4 and self.legalData5 and self.legalData6 and self.legalData7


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
        # print("==========================================================")
        while(index<num_bytes):
            
            # get channel number
            channel = data[index];
            index += 1;

            # print("channel nr",channel)
            
            # get number of values
            nr_of_values = int.from_bytes(data[index:index+2], byteorder='little', signed=False)
            index+=2;

            # print("nr_of_values",nr_of_values)
            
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
                print("Error: unknown channel number: ", channel)
                
                break

        # diff0 = np.diff(self.timestamps0)
        # diff1 = np.diff(self.timestamps1)
        # diff2 = np.diff(self.timestamps2)
        # diff3 = np.diff(self.timestamps3)
        # diff4 = np.diff(self.timestamps4)
        # diff5 = np.diff(self.timestamps5)
        # diff6 = np.diff(self.timestamps6)
        # diff7 = np.diff(self.timestamps7)

        # self.legalData0 = self.checkLegalityOfCH(diff0)
        # self.legalData1 = self.checkLegalityOfCH(diff1)
        # self.legalData2 = self.checkLegalityOfCH(diff2)
        # self.legalData3 = self.checkLegalityOfCH(diff3)
        # self.legalData4 = self.checkLegalityOfCH(diff4)
        # self.legalData5 = self.checkLegalityOfCH(diff5)
        # self.legalData6 = self.checkLegalityOfCH(diff6)
        # self.legalData7 = self.checkLegalityOfCH(diff7)

        # print("====================================================================================")

        





def load_data(file_path):
    
    with open(file_path,"rb") as file:
     data = file.read()
     
    num_bytes = len(data)
    
    channelDataContainer = ChannelDataContainer()
    channelDataContainer.runParsing(data,num_bytes)

    
    
    voltage_values= np.float32(channelDataContainer.dataCH2)/250;#signal.decimate(voltage_values, 4)/2500
    current_values = np.float32(channelDataContainer.dataCH3)/2500#signal.decimate(current_values, 4)/2500
    
    
    legal_data = channelDataContainer.checkLegality()

    
    return channelDataContainer, legal_data


def load_data_old(file_path):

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
        print("All diff values lie between 250 and 255")
        legal_data=1
    else:
        print("Not all diff values lie between 250 and 255")
        print("Elements of diff outside the range [245, 255]:")
        out_of_range_diff = diff[(diff < 245) | (diff > 255)]
        print(out_of_range_diff)
        legal_data=0

    print("max diff in timestamps: ", np.max(diff[0:200000]))

    # voltage_values= signal.decimate(voltage_values, 4)/2500
    # current_values = signal.decimate(current_values, 4)/2500

    channelDataContainer = ChannelDataContainer()
    
    for i in range(len(voltage_values)):
        channelDataContainer.dataCH2.append(voltage_values[i])
        channelDataContainer.dataCH3.append(current_values[i])
        channelDataContainer.timestamps2.append(timestamps[i])
        channelDataContainer.timestamps3.append(timestamps[i])
        
    channelDataContainer.legalData2 = legal_data
    channelDataContainer.legalData3 = legal_data

    return channelDataContainer,legal_data


def file_modified_before(file_path, target_date):
    try:
        # Get creation time in seconds since the epoch
        creation_time = os.path.getmtime(file_path)

        # Convert creation time to a readable format
        if platform.system() == 'Windows':
            # Windows returns creation time in seconds since the epoch
            creation_time_str = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(creation_time))
        else:
            # Other platforms (e.g., Unix) return creation time in seconds with fractions
            creation_time_str = time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(creation_time))

        # Compare creation time with the target date
        target_timestamp = time.mktime(time.strptime(target_date, '%Y-%m-%d'))
        return creation_time < target_timestamp

    except Exception as e:
        print(f"Error: {e}")
        return False