import struct
import matplotlib.pyplot as plt
import numpy as np
import scipy.signal as signal
import time
import os
import platform
from numba import njit
from DW_Controller.logger_config import LoggerConfig, ChannelConfig

def parse_spectrum(data):
    length_spectrum = 4551
    """Extract spectrum data from UDP packet."""
    index = 0

    # # Parse channel number (1 byte)
    # channel_nr = data[index]
    # index += 1
    # # print(f"Channel: {channel_nr}")

    # nr_of_values = bytes_to_int(data,index)
    # index += 2

    # Parse timestamp (4 bytes)
    timestamp = int.from_bytes(data[index:index + 4], byteorder='little', signed=False)
    index += 4

    # Parse spectrum (4551 floats, 4 bytes each)
    spectrum = np.frombuffer(data[index:index + length_spectrum * 4], dtype=np.float32, count=length_spectrum)
    index += length_spectrum * 4

    # Parse monitor track values (50 floats)
    n_mon_tracks = 50
    mon_track_values = np.frombuffer(data[index:index + n_mon_tracks * 4], dtype=np.float32, count=n_mon_tracks)
    index += n_mon_tracks * 4

    # Parse number of monitor tracks (4 bytes, integer)
    n_mon_tracks = int.from_bytes(data[index:index + 4], byteorder='little', signed=False)
    index += 4

    # print(f"Received {index} bytes")
    
    return {"timestamp": timestamp, "spectrum": spectrum, "mon_track_values": mon_track_values}

def bytes_to_int(data, i):
    # Extract two bytes from the data starting at index i
    byte1 = data[i]
    byte2 = data[i + 1]

    # Convert bytes to an integer, considering little-endian order
    value = (byte2 << 8) | byte1

    # If the number is signed and the most significant bit is set, convert to negative
    if value & 0x8000:  # Check if the highest bit is set for a signed 16-bit integer
        value -= 65536

    return value

class SpectrumData():
    def __init__(self,index):
        self.timestamps = []
        self.spectra= []
        self.sync_timestamps = []  # timestamp of previous UI data packet, used to synchronize in replay
        self.mon_track_values = []
        self.n_mon_tracks = 0
        self.index = index
        self.legal_data = 0

    def resetBuffer(self):
        self.spectra = []
        self.timestamps = []
        self.sync_timestamps = []

    def appendData(self,item):
        
        self.spectra.append(item)

    def appendTimestamp (self,timestamp):
        self.timestamps.append(timestamp)

    def appendSyncTimestamp(self, timestamp):
        self.sync_timestamps.append(timestamp)

    def checkLegality(self,lower_bound=780,upper_bound=820):

        if (len(self.timestamps)>0):
            diff = np.diff(self.timestamps)
            self.legal_data = 0;

            if all(x==1 for x in diff):
                # print("All diff values lie between 250 and 255")
                self.legal_data=1
            else:
                print(f"Unexpected timestamp difference in Spectrometry legailty check: expected: {1}, illegal values: {[x for x in diff if x != 1]}")
                # print("Elements of diff outside the range [245, 255]:")
                out_of_range_diff = diff[(diff < 1) | (diff >1)]
                print(out_of_range_diff)
                self.legal_data=0
        else:
            self.legal_data = 1

        return self.legal_data


class ChannelData():
    
    def __init__(self, index):
        
        self.data = []
        self.timestamps = []
        self.index = index
        self.legal_data = 0
        
    def resetBuffer(self):
        self.data = []
        self.timestamps = []
        
    def appendData(self,item):
        
        self.data.extend(item)
    def appendDataSingle(self,item):
        self.data.append(item)
    
    def appendTimestamp (self,timestamp):
        self.timestamps.append(timestamp)
        
    def scaleChannel(self,scale,offset):
        
        self.data = np.float32(self.data)*scale+offset
        
    def checkLegality(self,lower_bound=245,upper_bound=255):
        
        if (len(self.timestamps)>0):
            diff = np.diff(self.timestamps)
            self.legal_data = 0;

            if all((lower_bound <= x <= upper_bound) or (x==0) for x in diff):
                # print("All diff values lie between 250 and 255")
                self.legal_data=1
            else:
                print("Not all diff values lie between 250 and 255 channel nr: ", self.index)
                # print("Elements of diff outside the range [245, 255]:")
                out_of_range_diff = diff[(diff < lower_bound) | (diff > upper_bound)]
                print(out_of_range_diff)
                self.legal_data=0
        else: # no data is also legal
            self.legal_data = 1

        # print(f"legality for channel {self.index} is {self.legal_data}")

        return self.legal_data
    
    def getElapsedTime(self):
        if (len(self.timestamps)==0):
            return 0;
        else:
            return np.float32(self.timestamps[-1]-self.timestamps[0])/10000
    
    def transformData(self,scale, offset): # transform data from adc value to voltage value (float) with scale and offset
        
        return np.float32(self.data)*scale+offset
        
      

class ChannelDataContainer():

    # channel_read_remapping = {
    #     0: 2,
    #     1: 3,
    #     2: 0,
    #     3: 1,
    #     2: 16,
    # }
    
    channels = []
    timestamps = []
    channel_fs = []
    channel_num_values = []
    
    
    def __init__(self, nr_of_channels):
        # print("nr of channels for Channel Data Container", nr_of_channels)
        self._sync_timestamp = 0
        self.nr_of_channels = nr_of_channels
        self.parsing_error = 0;
        for i in range(nr_of_channels):
            if i == 29:
                self.channels.append(SpectrumData(i))
            else:
                self.channels.append(ChannelData(i))
            
        
        print("nr_of_channels Channel Data COntainer, ",nr_of_channels)
        for i in range(nr_of_channels):
            self.channel_fs.append(0);
            self.channel_num_values.append(0);
            self.timestamps.append([])
            
                  
     
    def checkLegality(self):
        
        overall_legal = 1;
        
        
        for ch in self.channels:

            if ch.index==28:
                lower_bound = 1900
                upper_bound = 2100
            else:
                lower_bound = 150
                upper_bound = 350

            overall_legal = overall_legal and ch.checkLegality(lower_bound, upper_bound)
            
        return overall_legal;


    def resetBuffers(self):

        for ch in self.channels:
            ch.resetBuffer()
            
        self.channel_fs = []
        self.timestamps = []
        self.channel_num_values = []
        
        for i in range(self.nr_of_channels):
            self.channel_fs.append(0.0);
            self.channel_num_values.append(0);
            self.timestamps.append([])
            
    def resetChannel(self, index):
        self.channels[index].resetBuffer()
        self.parsing_error = 0;
        
    
        

        
        

    def runParsing(self, data, num_bytes):
        
        # print("====================PARSE START===========================")
        
        index = 0
        counter = 0
        total_time = 0
        device_flag = 0
        self._sync_timestamp = 0
        print("parsed data, numBytes : ", num_bytes)
        # print("==========================================================")
        while(index<num_bytes):
            # print("index: ", index)
            # print(f"Start parsing data of length: {len(data)}, index = {index}")
            
            # get channel number
            channel = data[index];

  
            # if channel in self.channel_read_remapping.keys(): 
            #     channel = self.channel_read_remapping[channel]  # TODO: remove remapping when no longer needed.
                
            #     print(f"Remapped channel to: {channel}")
            index += 1;
            
            # ToDo Switch Digital Channel and Oxygen channel to prevent thes post ordering --> channel 17 in python is a digital channel
            if (channel==17):
                channel=28 # according to config should be oxygen channel

            if (channel==100): # spectrometer is transferred as channel 100
                channel=29

            # print(f"Parse channel: {channel}")

            
            # print("channel: ", channel)
            
            # get number of values
            nr_of_values = bytes_to_int(data,index)
            # print("nr of values :", nr_of_values)
            # print(len(self.channel_num_values))
            
            if (channel>=0 and channel<=29):
                if (self.channel_num_values[channel]>0 and self.channel_num_values[channel]!=nr_of_values):
                    print("inconsistent data")
            else:
                print("Error: illegal channel number, channel: ", channel)
    
                self.parsing_error = 1;
                break;
            
            index+=2;
            
            # get timestamp
            timestamp = int.from_bytes(data[index:index+4], byteorder='little', signed=False)
            index+=4;
            
            # print("timestamp: ", timestamp)
            if channel == 29:  # TODO: Change to proper spectroscopy channel, and proper handling for device channels
               
                self.channel_num_values[channel]=nr_of_values
                result_spectrum = parse_spectrum(data[index:index+nr_of_values])
                self.channels[channel].appendData(result_spectrum["spectrum"])
                self.channels[channel].appendTimestamp(result_spectrum["timestamp"])
                self.channels[channel].appendSyncTimestamp(self._sync_timestamp)
                device_flag = 1

                index += nr_of_values  # parse float
            
            elif (channel<16): # analog channels
                if channel == 2: #sync with current channel
                    self._sync_timestamp = timestamp  # set sync timestamp for device data
                
                # todo: Remove offset index
                self.channel_num_values[channel]=nr_of_values
                self.channels[channel].appendTimestamp(timestamp)
                self.timestamps[channel].append(np.float32(timestamp/10000))
                result=self.parseArray(data[index:index+2*nr_of_values],nr_of_values)
                index+=nr_of_values*2
                self.channels[channel].appendData(result)
               
            elif(channel==16):
                
                for i in range(16,16+12):
                    self.timestamps[i].append(np.float32(timestamp/10000))
                    self.channels[i].appendTimestamp(timestamp)
                    self.channel_num_values[i]=nr_of_values
                # parse digital data
                for i in range(nr_of_values):
                    lower_byte = data[index]
                    upper_byte = data[index+1]
                    for j in range(16,16+12):
                        if ((j-16)<8):
                            self.channels[j].appendDataSingle((lower_byte>>(j-16))&0b1)
                        else:
                            self.channels[j].appendDataSingle((upper_byte>>(j-16-8))&0b1)
                        
                    index+=2      
            elif(channel==28):
                # nr_of_values = 2;
                self.channel_num_values[channel]=nr_of_values
                self.channels[channel].appendTimestamp(timestamp)
                self.timestamps[channel].append(np.float32(timestamp/10000))
                result=self.parseArray(data[index:index+2*nr_of_values],nr_of_values)
                self.channels[channel].appendData(result)
                index+=nr_of_values*2;          
            else:
                print("Error: illegal channel number")

        return device_flag
                
        # print("====================PARSE STOP===========================")
                
    def syncChannels(self):
        max_timestamp = 0;   

        for i in range(28):
            
            if (len(self.channels[i].timestamps)>0):
                if (self.channels[i].timestamps[0]>max_timestamp):
                    max_timestamp = self.channels[i].timestamps[0];
                # print(f"timestamp 0 for ch{i}: {self.channels[i].timestamps[0]}")

        # print(max_timestamp)

        # sync data : remove all data that occur more than 12ms before the max timesamp
        for i in range(self.nr_of_channels):
            if (len(self.channels[i].timestamps)>0):
                while (self.channels[i].timestamps[0]<(max_timestamp-125)):
                    
                    # pop first timestamp elemnts
                    self.channels[i].timestamps.pop(0);
                    
                    # pop data elements according to number of values
                    for k in range(self.channel_num_values[i]):
                        self.channels[i].data.pop(0);
                
        # print("synced channels: ")        
        # for i in range(29):
            
        #     if (len(self.channels[i].timestamps)>0):
        #         if (self.channels[i].timestamps[0]>max_timestamp):
        #             max_timestamp = self.channels[i].timestamps[0];
        #         print(f"timestamp 0 for ch{i}: {self.channels[i].timestamps[0]}")

                
   
    @staticmethod
    @njit
    def testJit(data, num_bytes):
        dummy = 0
        for i in range(num_bytes//2):
            # Extract two bytes from the data starting at index i
            byte1 = data[i]
            byte2 = data[i + 1]

            # Convert bytes to an integer, considering little-endian order
            value = (byte2 << 8) | byte1

            # If the number is signed and the most significant bit is set, convert to negative
            if value & 0x8000:  # Check if the highest bit is set for a signed 16-bit integer
                value -= 65536  # Convert to negative value
            # dummy = int.from_bytes(data[i:i+2], byteorder='little',signed='True')
            # dummy = int.from_bytes(data[i:i+2], byteorder='little', signed=True)
        
    def getChannelFs(self):
        
        for i in range(self.nr_of_channels):
            if (self.channel_num_values[i]>0):
                if (i==28):
                    self.channel_fs[i] = (np.round(1/np.mean(np.diff(self.timestamps[i]))*self.channel_num_values[i],0))
                elif i == 29:
                    self.channel_fs[i] = 0
                else:    
                    self.channel_fs[i] = (np.round(1/np.mean(np.diff(self.timestamps[i]))*self.channel_num_values[i]/100,0)*100)
        
        return self.channel_fs
    @staticmethod
    @njit
    def parseArray(data,nr_of_values):
        result = np.zeros(nr_of_values, dtype=np.int16)
        for i in range(nr_of_values):
            byte1 = data[2*i]
            byte2 = data[2*i + 1]
            value = (byte2 << 8) | byte1
            if value & 0x8000:
                value -= 65536
                
            result[i] = value
        
        return result
                
        

def load_data(file_path):
    

    with open(file_path,"rb") as file:
     data = file.read()

    num_bytes = len(data)
    
    channelDataContainer = ChannelDataContainer(30)

    channelDataContainer.runParsing(data,num_bytes)

    # start = time.time()
    # for i in range(10):
    #     # channelDataContainer.testJit(data,num_bytes)
    # stop = time.time()
    # print("testJit: ", (stop-start)/10)
    
    
    # voltage_values= np.float32(channelDataContainer.dataCH2)/250;#signal.decimate(voltage_values, 4)/2500
    # current_values = np.float32(channelDataContainer.dataCH3)/2500#signal.decimate(current_values, 4)/2500
    
    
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

    channelDataContainer = ChannelDataContainer(30)
    
    for i in range(len(voltage_values)):
        channelDataContainer.dataCH2.append(voltage_values[i])
        channelDataContainer.dataCH3.append(current_values[i])
        channelDataContainer.timestamps2.append(timestamps[i])
        channelDataContainer.timestamps3.append(timestamps[i])
        
    channelDataContainer.legalData2 = legal_data
    channelDataContainer.legalData3 = legal_data

    return channelDataContainer,legal_data


def file_created_before(file_path, target_date):
    try:
        # Get creation time in seconds since the epoch
        modified_time = os.path.getmtime(file_path)
        creation_time = os.path.getctime(file_path) # somehow on windows it is swapped
        
        if (modified_time < creation_time):
            creation_time = modified_time

        # Compare creation time with the target date
        target_timestamp = time.mktime(time.strptime(target_date, '%Y-%m-%d'))
        return creation_time < target_timestamp

    except Exception as e:
        print(f"Error: {e}")
        return False
    
def is_legal_data(file_path, old_file=False):
    is_legal = True
    reading = True
    with open(file_path,"rb") as file:
        if old_file:
            previous_timestamp = None
            while reading:
                binary_data = file.read(8)
                timestamp = struct.unpack("I",binary_data[:4])[0]
                _ = struct.unpack("h",binary_data[4:6])[0]  # ignore voltage data
                _ = struct.unpack("h",binary_data[6:])[0]  # ignore current data

                if previous_timestamp:
                    diff = previous_timestamp - timestamp
                    if not (((diff >= 245) & (diff <= 255))|(diff==0)):
                        is_legal = False
                        reading = False
        else:
            previous_timestamps = {}
            while reading:
                channel = file.read(1)
                if channel == b'':  # EOF
                    reading = False
                else:
                    channel = int.from_bytes(channel, byteorder='little', signed=False)
                    nr_of_values = bytes_to_int(file.read(2), 0)
                    if channel <= 16 or channel == 28:
                        nr_of_values *= 2
                    timestamp = int.from_bytes(file.read(4), byteorder='little', signed=False)
                    _ = file.read(nr_of_values)  # channel data, ignored
                    
                    prev = previous_timestamps.get(channel, -1)
                    if prev >= 0:
                        if channel == 28:
                            lower_bound = 1900
                            upper_bound = 2100
                        else:
                            lower_bound = 150
                            upper_bound = 350
                        diff = timestamp - prev
                        if not (lower_bound <= diff <= upper_bound):
                            is_legal = False
                            reading = False
    return is_legal
                

    