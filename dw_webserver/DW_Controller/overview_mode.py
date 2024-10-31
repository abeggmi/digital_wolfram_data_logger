import eventlet
eventlet.monkey_patch()

# from threading import Thread
# from threading import Event

from DW_Controller.load_data import ChannelDataContainer
import time
import numpy as np
from scipy import signal

class OverviewMode():
    # constructor
    def __init__(self, model,socketio, loggerConfig,namespace='/test'):
        self.model = model          # model object: DWModel
        self.socketio = socketio
        self.namespace = namespace
        self.loggerConfig = loggerConfig
        # self._run_measurement = Event()
        # self._stop_thread = Event()
        # self._stop_thread.clear()
        # self._run_measurement.clear()
        
        
        
        # channel data container
        self.channelDataContainer = ChannelDataContainer(self.loggerConfig.nr_of_channels)
        self.voltage_data = None
        self.current_data = None
        self.motor_voltage = None
        self.motor_current = None
        self.endswitch = None
        self.tacho_data = None
        self.toothrack_data = None
        self.z_axis_data = None
        
    
        # parameters
        self.index = 0
        self.index_oxygen=0
        self.replay_speed = 0.25
        self.nr_of_pakets = None
        
    def load_data(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.index =0
        self.index_oxygen = 0;
        
        with open(file_path,"rb") as file:
            data = file.read()
     
        num_bytes = len(data)
        
        start = time.time()
        self.channelDataContainer.runParsing(data,num_bytes)
        # self.channelDataContainer.syncChannels()
        stop = time.time()
        print("parse data took: ", stop-start)
     
        # reset all channels that are not active, the others are scaled
        for ch in self.loggerConfig.channels:
            if ch.active == 0:
                self.channelDataContainer.channels[ch.channel_index].resetBuffer()
            else:
                self.channelDataContainer.channels[ch.channel_index].scaleChannel(ch.scale,ch.offset)
                
        legal_data = self.channelDataContainer.checkLegality()
        channel_fs = self.channelDataContainer.getChannelFs();
        channel_fs[28]=5;
        print("channel fs: ", channel_fs)
        
        for i in range(self.loggerConfig.nr_of_channels): 
            self.loggerConfig.channels[i].fs = channel_fs[i];
            
        for ch in self.loggerConfig.channels:
            if ch.active == 1:
                print("elapsed time channel: ", ch.channel_index, " : ", self.channelDataContainer.channels[ch.channel_index].getElapsedTime())
                
            

        return legal_data, self.loggerConfig
    
    def sendData(self):
        
        send_buf = None
        for ch in self.loggerConfig.channels:
            if ch.active == 1:
                if (ch.fs==40000):
                    send_buf = signal.decimate(self.channelDataContainer.channels[ch.channel_index].data,100);
                else:
                    send_buf = self.channelDataContainer.channels[ch.channel_index].data;
                    
                print("channel index: ", ch.channel_index, " len buf: ", len(send_buf))
                
                
                self.socketio.emit('send_ch_overview', {'data': send_buf.tolist(), 'channel': ch.channel_index}, namespace=self.namespace)
                
            
                time.sleep(1)
                
    def runAlgo(self):
        
       nr_of_chunks = len(self.channelDataContainer.channels[2].data)//1000;
       
       dashboard_string = "";
       for i in range(1000):
            if (self.model.mode):
                self.model.evaluateData(self.voltage_data[self.index:self.index+1000],self.current_data[self.index:self.index+1000],self.toothrack_data[self.index:self.index+1000],self.z_axis_data[self.index:self.index+1000])
        