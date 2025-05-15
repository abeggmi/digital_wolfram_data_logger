
# from threading import Thread
# from threading import Event

from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.condition_tracker import ConditionTracker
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
        
        # condition tracker --> used to update client when conditions changeds
        self.conditionTracker = ConditionTracker(model,self.socketio)
        
        # channel data container
        self.channelDataContainer = ChannelDataContainer(30)          # TODO will be replcaed as soon as channel dataa and device is streamed seperately. self.loggerConfig.nr_of_channels) #self.loggerConfig.nr_of_channels
        self.voltage_data = None
        self.current_data = None
        self.motor_voltage = None
        self.motor_current = None
        self.endswitch = None
        self.tacho_data = None
        self.toothrack_data = None
        self.z_axis_data = None
        self.ground_data = None
        
    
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
                
            
                time.sleep(0.1)
                
    def runAlgo(self):
        self.model.reset()
        self.conditionTracker.reset_conditions()
        
        nr_of_chunks = len(self.channelDataContainer.channels[2].data)//1000;
        start = time.time()
        dashboard_string = "";
        for i in range(nr_of_chunks):
            try:
                
                if (self.model.mode==0):
                    condition = self.model.evaluateData(self.channelDataContainer.channels[2].data[i*1000:i*1000+1000],self.channelDataContainer.channels[3].data[i*1000:i*1000+1000],self.channelDataContainer.channels[4].data[i*10:i*10+10],self.channelDataContainer.channels[7].data[i*10:i*10+10])
                else:
                    condition = self.model.evaluateData(self.channelDataContainer.channels[2].data[i*1000:i*1000+1000],self.channelDataContainer.channels[3].data[i*1000:i*1000+1000],toothrack_data=None, z_axis_data=None, ground_data=None, motor_voltage=self.channelDataContainer.channels[11].data[i*1000:i*1000+1000],endswitch=self.channelDataContainer.channels[9].data[i*10:i*10+1000],tacho_data=self.channelDataContainer.channels[15].data[i*10:i*10+1000])

                self.conditionTracker.add_condition(condition)
                flag =self. conditionTracker.check_condition_changed()
                if (flag):
                    print("condition for time: ", i*0.05, " : ", condition)
                    print("=====================================")
            except:
                print("error in algo")
                break;
            
        stop = time.time()
        print("algo took: ", stop-start)
        
        self.model.reset()
        self.conditionTracker.reset_conditions()