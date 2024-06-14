
from threading import Thread
from threading import Event
import time 
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit

# from DW_Model.model import DWModel
from DW_Controller.condition_tracker import ConditionTracker
from  scipy import signal
from DW_Controller.load_data import ChannelDataContainer, load_data_old
import numpy as np
import eventlet

class ReplayThread():
    # constructor
    def __init__(self, model,socketio, loggerConfig,namespace='/test'):
        self.model = model          # model object: DWModel
        self._stop_thread = Event()
        self._replay_running = Event()
        self._stop_thread.clear()
        self._replay_running.clear()
        self.socketio = socketio
        self.namespace = namespace
        self.loggerConfig = loggerConfig
        self.mode = 1 # 0: normal, 1: orbital
        
        # data container used for condition finding
        # self.conditionFinder = DataHandler()
        self.conditionTracker = ConditionTracker(self.socketio)
        self.channelDataContainer = ChannelDataContainer(self.loggerConfig.nr_of_channels)
        self.voltage_data = None
        self.current_data = None
        
        # parameters
        self.index = 0
        # self.nr_of_datapoints = 500
        # self.resample_factor = 4
        self.replay_speed = 0.25
        # self.nr_of_pakets = None
        
        # # scaling for channels
        # self.ch2_scaling = 1000/2.89
        # self.ch3_scaling = 512.8
        # self.ch2_intercept = 0.4935
        # self.ch3_intercept = 0
        # self.adc_scaling = 25000
        

        
    def run(self):
        print("Hello from Replay Thread")
        
        # send_data = np.zeros(2*self.nr_of_datapoints+80) # 500 data points for ch2 and ch3, 20 data points for additional 4 channels
        
        
        while not self._stop_thread.is_set():
            while self._replay_running.is_set():
                start = time.time()
                # print("start replay")
                # extract data from channelDataContainer
                send_buffer=[]
                try:
                    # transform each channel with scale and offset and assign it directly to the send_buffer
                    for ch in self.loggerConfig.channels:
                        # obtain index
                        ch_index = ch.channel_index
                        # get nr of values that are posted in one round for this channel (0.05 is the send interval)
                        nr_of_values_ch= np.int32(np.round(0.05*ch.fs/ch.resample_factor,0))
                        # print("CH", ch_index)
                        # print("nr of values", nr_of_values_ch)
                        # check if corresponding channel data is available in channelDataContainer
                        if (nr_of_values_ch>0):
                            
                            # transform and downsample data as required
                            if (ch.resample_factor>1):
                                data_tmp = signal.decimate(np.float32(self.channelDataContainer.channels[ch_index].data[self.index*nr_of_values_ch*ch.resample_factor:self.index*nr_of_values_ch*ch.resample_factor+nr_of_values_ch*ch.resample_factor])*ch.scale+ch.offset, ch.resample_factor);
                            else:
                                data_tmp = np.float32(self.channelDataContainer.channels[ch_index].data[self.index*nr_of_values_ch*ch.resample_factor:self.index*nr_of_values_ch*ch.resample_factor+nr_of_values_ch*ch.resample_factor])*ch.scale+ch.offset
                            # print(f"value for ch {ch.channel_index} : ", ch.channel_index,data_tmp[0:10])
                                
                            # append tmp data to send_buffer
                            for i in range(len(data_tmp)):
                                send_buffer.append(data_tmp[i])
                        
                    send_data = np.asarray(send_buffer)
                    # print("socketio emit ", len(send_data))
                    # print("index: ", self.index )
                    self.socketio.emit('update_data_replay', {'data': send_data.tolist()}, namespace='/test')
                except Exception as error:
                    print("Error in replay mode", error)
               
                for i in range(2):
                    offset = self.index*2000+i*1000; # HARDCODED!!
                    offset_400hz = self.index*20+i*10; # HARDCODED!!
                    
                    # offset = self.index*self.channelDataContainer.channel_num_values[2]/2*self.resample_factor+i*self.channelDataContainer.channel_num_values[2]
                    try:
                        if (self.mode==1):
                            # run algo
                            condition = self.model.evaluateData(self.voltage_data[offset:offset+1000],self.current_data[offset:offset+1000],self.motor_voltage[offset:offset+1000],self.endswitch[offset_400hz:offset_400hz+10],self.tacho_data[offset_400hz:offset_400hz+10])
                        
                            # get localisation
                            loc = self.model.dw_algorithm.getLoc()
        
                        else:
                            condition = self.model.evaluateData(self.voltage_data[offset:offset+1000],self.current_data[offset:offset+1000])                
                        
                        
                        self.conditionTracker.add_condition(condition)
                        flag =self. conditionTracker.check_condition_changed()
                        # if (flag):
                        #     print("condition for time: ", self.index*0.05, " : ", condition)
                        #     print("=====================================")
                    except:
                        print("Error in condition tracker")
                
                stop = time.time()
                elapsed_time = stop-start;
                # print("Elapsed time: ", elapsed_time)
                #eventlet.sleep(0.035*1/self.replay_speed-elapsed_time)  # Adjust the sleep time based on your desired update rate
                
                # time.sleep(1)
                # increment index
                self.index+=1
                if (self.index>=self.nr_of_pakets):
                    print("STOP REPLAY !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                    self.index = 0
                    self._replay_running.clear()
                    print("Dataset finished, stopping replay mode")
                    print("model ocal list: ", self.model.dw_stats.ocal_list)
                    self.socketio.emit('replay_finished', {'data': 'success'}, namespace='/test')
                
                # sleep for defined time that decides the replay speed
                eventlet.sleep(0.04*1/self.replay_speed)
                
            eventlet.sleep(0.1) # to ensure yielding of the thread
                
    def startReplay(self):
        print("Replay Thread: start replay")
        if (self.voltage_data is None or self.current_data is None):
            print("No data to replay")
            return
        else:
            # get nr of pakets for each channel, take smallest number
            print("start Replay")
            nr_of_pakets = []
            for i in range(self.loggerConfig.nr_of_channels):
                if (len(self.channelDataContainer.channels[i].data)>0 and self.channelDataContainer.channel_num_values[i]/2>0):
                    # print("channel ", i)
                    # print(len(self.channelDataContainer.channels[i].data))
                    # print(self.channelDataContainer.channel_num_values[i]/2)
                    nr_of_pakets.append(len(self.channelDataContainer.channels[i].data)/ self.channelDataContainer.channel_num_values[i]/2) # intervall is 0.05 and not 0.025 , num values corresponds to 0.025
                   
            self.nr_of_pakets = np.min(nr_of_pakets)
            print(self.nr_of_pakets)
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
        
        start = time.time()
        self.channelDataContainer.runParsing(data,num_bytes)
        stop = time.time()
        print("parse data took: ", stop-start)
        
        # scale data 
        ch = self.loggerConfig.channels[2]
        self.voltage_data= np.float32(self.channelDataContainer.channels[2].data)*ch.scale+ch.offset
        ch = self.loggerConfig.channels[3]
        self.current_data =np.float32(self.channelDataContainer.channels[3].data)*ch.scale+ch.offset
        if (self.mode==1):
            ch = self.loggerConfig.channels[15]
            self.tacho_data = np.float32(self.channelDataContainer.channels[15].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[11]
            self.motor_voltage = np.float32(self.channelDataContainer.channels[11].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[12]
            self.motor_current = np.float32(self.channelDataContainer.channels[12].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[9]
            self.endswitch = np.float32(self.channelDataContainer.channels[9].data)*ch.scale+ch.offset
                
        legal_data = self.channelDataContainer.checkLegality()
        channel_fs = self.channelDataContainer.getChannelFs();
        
        for i in range(self.loggerConfig.nr_of_channels):
            self.loggerConfig.channels[i].fs = channel_fs[i];
            
        
        return legal_data, self.loggerConfig
    
    def load_data_old(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.channelDataContainer,legal_data=load_data_old(file_path)
        
        return legal_data
        
        
    def reset(self):
        self.index = 0
        self.model.dw_algorithm.reset()
          # if ocal value is available, add it to dw_algorithm
        if (self.model.dw_stats.ocal_list!=[]): 
            self.model.dw_algorithm.setOcal(self.model.dw_stats.ocal_list[-1])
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
        
    
