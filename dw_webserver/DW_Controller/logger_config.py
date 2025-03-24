

import numpy as np

# Class to Store Logger Configuration
# contains information and configuration about all IO's
# - signal_type = 'a' = analog, 'd' = digital
# - range = [lower, upper]
# - scale = convert adc value y = ax+b where a = scale
# - offset = convert adc value --> y = ax+b where b = offset
# - name = name of signal eg. motor, voltag, current, distance....


class ChannelConfig:
    
    channel_index = None
    signal_type = None
    name = None
    range_lower = None
    range_upper = None
    scale = None
    offset = None
    fs = None
    resample_factor = None 
    active = None
    axis = None
    
    def __init__(self,channel_index,name,signal_type,range_lower, range_upper,scale,offset,fs, resample_factor, active,axis):
        self.channel_index = channel_index
        self.name = name
        self.signal_type = signal_type
        self.range_lower = range_lower
        self.range_upper = range_upper
        self.scale = scale
        self.offset = offset
        self.fs = fs
        self.resample_factor = resample_factor
        self.active = active
        self.axis=axis
        
    def print(self):
        print("========================================")
        print("Channel Info: ")
        print("========================================")
        print("index:           ", self.channel_index)
        print("name:            ", self.name)
        print("signal_type:     ", self.signal_type)
        print("range_lower:     ", self.range_lower)
        print("range_upper:     ", self.range_upper)
        print("scale:           ", self.scale)
        print("offset:          ", self.offset)
        print("fs:              ", self.fs)
        print("resample_factor: ", self.resample_factor)
        print("axis index:      ", self.axis)
        print("========================================")
        
        


class LoggerConfig:
    
    nr_of_channels = 29 # 16 analog channels, 12 digital channels, 1 channel for oxygen value
    channels = []
    
    def __init__(self, config):

        for channel in config['channel']:
            self.channels.append(ChannelConfig(
                channel['index'],
                channel['name'],
                channel['signal_type'],
                channel['range_lower'],
                channel['range_upper'],
                channel['scale'],
                channel['offset'],
                channel['fs'],
                channel['resample_factor'],
                channel['active'],
                channel['axis']
                
            ))
            
    def reset(self):
        self.channels = []
        
    def setConfig(self,config):
         for channel in config['channel']:
            self.channels.append(ChannelConfig(
                channel['index'],
                channel['name'],
                channel['signal_type'],
                channel['range_lower'],
                channel['range_upper'],
                channel['scale'],
                channel['offset'],
                channel['fs'],
                channel['resample_factor'],
                channel['active'],
                channel['axis']
            ))

            
        
        
