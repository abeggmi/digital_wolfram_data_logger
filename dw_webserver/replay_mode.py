
from threading import Thread
from threading import Event
import time 
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit

from DW_Classes.DW_Condition_Classes import DataHandler
from condition_tracker import ConditionTracker
from  scipy import signal
from load_data import ChannelDataContainer, load_data_old
import numpy as np
import eventlet

class ReplayThread():
    # constructor
    def __init__(self, socketio, loggerConfig,namespace='/test'):
        self._stop_thread = Event()
        self._replay_running = Event()
        self._stop_thread.clear()
        self._replay_running.clear()
        self.socketio = socketio
        self.namespace = namespace
        self.loggerConfig = loggerConfig
        
        # data container used for condition finding
        self.conditionFinder = DataHandler()
        self.conditionTracker = ConditionTracker(self.socketio)
        self.channelDataContainer = ChannelDataContainer(self.loggerConfig.nr_of_channels)
        self.voltage_data = None
        self.current_data = None
        
        # parameters
        self.index = 0
        self.nr_of_datapoints = 500
        self.resample_factor = 4
        self.replay_speed = 0.25
        self.nr_of_pakets = None
        
        # scaling for channels
        self.ch2_scaling = 1000/2.89
        self.ch3_scaling = 512.8
        self.ch2_intercept = 0.4935
        self.ch3_intercept = 0
        self.adc_scaling = 25000
        

        
    def run(self):
        print("Hello from Replay Thread")
        
        send_data = np.zeros(2*self.nr_of_datapoints+80) # 500 data points for ch2 and ch3, 20 data points for additional 4 channels
        
        
        while not self._stop_thread.is_set():
            while self._replay_running.is_set():
                start = time.time()
                # extract data from channelDataContainer
                try:
                    send_data[0:self.nr_of_datapoints]= signal.decimate(self.voltage_data[self.index*self.nr_of_datapoints*self.resample_factor:self.index*self.nr_of_datapoints*self.resample_factor+self.nr_of_datapoints*self.resample_factor],self.resample_factor);
                    send_data[self.nr_of_datapoints:2*self.nr_of_datapoints]=signal.decimate(self.current_data[self.index*self.nr_of_datapoints*self.resample_factor:self.index*self.nr_of_datapoints*self.resample_factor+self.nr_of_datapoints*self.resample_factor], self.resample_factor);
                    if (len(self.channelDataContainer.dataCH1)>0):
                        send_data[1000:1020]= np.float32(self.channelDataContainer.dataCH1[self.index*20:self.index*20+20])/2500
                    if (len(self.channelDataContainer.dataCH4)>0):
                        send_data[1020:1040]= np.float32(self.channelDataContainer.dataCH4[self.index*20:self.index*20+20])/2500
                    if (len(self.channelDataContainer.dataCH0)>0):
                        send_data[1040:1060]= np.float32(self.channelDataContainer.dataCH0[self.index*20:self.index*20+20])/2500
                    if (len(self.channelDataContainer.dataCH7)>0):
                        send_data[1060:1080]= np.float32(self.channelDataContainer.dataCH7[self.index*20:self.index*20+20])/2500
                        
                    self.socketio.emit('update_data_replay', {'data': send_data.tolist()}, namespace='/test')
                except:
                    print("Error in replay mode")
               
                for i in range(2):
                    offset = self.index*self.nr_of_datapoints*self.resample_factor+i*1000
                    try:
                        condition = self.conditionFinder.run(self.voltage_data[offset:offset+1000],self.current_data[offset:offset+1000])                
                        self.conditionTracker.add_condition(condition)
                        flag =self. conditionTracker.check_condition_changed()
                        if (flag):
                            print("condition for time: ", self.index*0.05, " : ", condition)
                            print("=====================================")
                    except:
                        print("Error in condition tracker")
                
                stop = time.time()
                elapsed_time = stop-start;
                # print("Elapsed time: ", elapsed_time)
                #eventlet.sleep(0.035*1/self.replay_speed-elapsed_time)  # Adjust the sleep time based on your desired update rate
                eventlet.sleep(0.050*1/self.replay_speed)
                # time.sleep(1)
                # increment index
                self.index+=1
                if (self.index>=self.nr_of_pakets):
                    self.index = 0
                    self._replay_running.clear()
                    print("Dataset finished, stopping replay mode")
                    self.socketio.emit('replay_finished', {'data': 'success'}, namespace='/test')
                    
            eventlet.sleep(0.1) # to ensure yielding of the thread
                
    def startReplay(self):
        print("Replay Thread: start replay")
        if (self.voltage_data is None or self.current_data is None):
            print("No data to replay")
            return
        else:
            self.nr_of_pakets = len(self.voltage_data)//self.nr_of_datapoints//self.resample_factor
            self._replay_running.set()
        
    def isReplayRunning(self):
        return self._replay_running.is_set()
        
    def stopReplay(self):
        print("Replay Thread: stop replay")
        self._replay_running.clear()
        
    def clearReplay(self):
        print("Replay Thread: clear replay")
        self._replay_running.clear()
        self.reset() # reset all buffers and all information
        
    def setReplaySpeed(self, speed):
        self.replay_speed = speed
        
    def load_data(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.index =0
        
        with open(file_path,"rb") as file:
            data = file.read()
     
        num_bytes = len(data)
        
        self.channelDataContainer.runParsing(data,num_bytes)
        
        self.voltage_data= (np.float32(self.channelDataContainer.dataCH2)/self.adc_scaling-self.ch2_intercept)*self.ch2_scaling
        self.current_data = (np.float32(self.channelDataContainer.dataCH3)/self.adc_scaling-self.ch3_intercept)*self.ch3_scaling
        
        legal_data = self.channelDataContainer.checkLegality()
        
        return legal_data
    
    def load_data_old(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.channelDataContainer,legal_data=load_data_old(file_path)
        
        return legal_data
        
        
    def reset(self):
        self.index = 0
        self.conditionFinder = DataHandler()
        self.conditionTracker.reset_conditions()
        # self.channelDataContainer.resetBuffers()
        # self.voltage_data = None
        # self.current_data = None
        
    def resetData(self):
        self.channelDataContainer.resetBuffers()
        self.voltage_data = None
        self.current_data = None
        
        
        
    def stopThread(self):
        print("Bye from Replay Thread")
        self._stop_thread.set()
        # reset everything
        self.reset()
