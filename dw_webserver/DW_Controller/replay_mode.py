
from threading import Thread
from threading import Event
import time 
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import traceback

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
        self._flag_reset = False
        self.socketio = socketio
        self.namespace = namespace
        self.loggerConfig = loggerConfig
        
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

        self.spectrometer_data = None
        
        
        # parameters
        self.index = 0
        self._next_spectrometer_index = 0
        self.index_oxygen=0
        self.replay_speed = 0.25
        self.nr_of_pakets = None
        
        
        
    def run(self):
        print("Hello from Replay Thread")
        start = 0
        stop = 0
        condition = None
        # initialize location for orbital mode  
        loc = 0
        # initialize sync index for devices
        while not self._stop_thread.is_set():
            loc = 0
            loc_prev = 0
            while self._replay_running.is_set():
                                
                # reset buffers
                send_buffer=[]
                timestamp_of_channels= [];
                timestamp_current = 0;
                
                # Apply Algorithm to Data Chunks
                for i in range(2):
                    offset = self.index*2000+i*1000; # HARDCODED!!
                    offset_400hz = self.index*20+i*10; # HARDCODED!!
                    
                    # offset = self.index*self.channelDataContainer.channel_num_values[2]/2*self.resample_factor+i*self.channelDataContainer.channel_num_values[2]
                    try:
                        
                        if (self.model.mode==1):
                        
                            
                            # run algo
                            condition = self.model.evaluateData(self.voltage_data[offset:offset+1000],self.current_data[offset:offset+1000],toothrack_data=None,z_axis_data=None,ground_data=None,motor_voltage=self.motor_voltage[offset:offset+1000],endswitch=self.endswitch[offset_400hz:offset_400hz+10],tacho_data=self.tacho_data[offset_400hz:offset_400hz+10])
                        
                            # get localisation
                            loc = self.model.dw_algorithm.getLoc()
                            
                        else:
                            
                            condition = self.model.evaluateData(self.voltage_data[offset:offset+1000],self.current_data[offset:offset+1000], self.toothrack_data[offset_400hz:offset_400hz+10],self.z_axis_data[offset_400hz:offset_400hz+10], self.ground_data[offset_400hz:offset_400hz+10])                
                        
                        
                        self.conditionTracker.add_condition(condition)
                        flag =self. conditionTracker.check_condition_changed()
                        if (flag):
                            print("condition for time: ", self.index*0.05, " : ", condition)
                            print("=====================================")
                    except Exception as error:
                        print("Error in replay algorithm: ", traceback.format_exc())
                        
                # send localisation to frontend
                if not self._flag_reset and (self.model.mode==1): # orbital mode
                    if (loc!=loc_prev):
                        loc_prev = loc
                        # print("send loc: ", loc)
                        self.socketio.emit('update_localisation', {'data': loc}, namespace='/test')

                # Write Data To Send Buffer
                try:
                    # transform each channel with scale and offset and assign it directly to the send_buffer
                    for ch in self.loggerConfig.channels:
                        # obtain index
                        ch_index = ch.channel_index
                        # print("channel inded: ", ch_index)

                        # get nr of values that are posted in one round for this channel (0.05 is the send interval)
                        nr_of_values_ch= np.int32(np.round(0.05*ch.fs/ch.resample_factor,0))
                        
                        if (len(self.channelDataContainer.channels[ch_index].timestamps)>2*self.index and ch_index<28):
                            timestamp_of_channels.append(self.channelDataContainer.channels[ch_index].timestamps[2*self.index]);

                            
                        if (ch_index==28):
                            data_tmp = np.float32(-1)
                            timestamp_current = np.mean(timestamp_of_channels);
                            # print("timestamp_current", timestamp_current)
                            
                            nr_of_values_ch = 1;
                            if (len(self.channelDataContainer.channels[ch_index].timestamps)>self.index_oxygen):
                                timestamp_oxygen = self.channelDataContainer.channels[ch_index].timestamps[self.index_oxygen]
                                # print("timestamp oxygen: ", timestamp_oxygen)
                                if (abs(np.float32(timestamp_current)-np.float32(timestamp_oxygen))<250):
                                    
                                    # get oxygen value
                                    upper = self.channelDataContainer.channels[28].data[2*self.index_oxygen]&0xFFFF;
                                    lower = self.channelDataContainer.channels[28].data[2*self.index_oxygen+1]&0xFFFF;
    
                                    combined_uint32 = (upper<<16)|lower;
                                    data_tmp = np.float32(combined_uint32)/10000;
                                    # print("oxygen value: ", data_tmp)
                                    self.index_oxygen+=1;
                                    
                            send_buffer.append(data_tmp);
                        
                        # check if corresponding channel data is available in channelDataContainer
                        if (nr_of_values_ch>0 and ch_index<28):
                            
                            # transform and downsample data as required
                            if (ch.resample_factor>1):
                                data_tmp = signal.decimate(np.float32(self.channelDataContainer.channels[ch_index].data[self.index*nr_of_values_ch*ch.resample_factor:self.index*nr_of_values_ch*ch.resample_factor+nr_of_values_ch*ch.resample_factor])*ch.scale+ch.offset, ch.resample_factor);
                            else:
                                data_tmp = np.float32(self.channelDataContainer.channels[ch_index].data[self.index*nr_of_values_ch*ch.resample_factor:self.index*nr_of_values_ch*ch.resample_factor+nr_of_values_ch*ch.resample_factor])*ch.scale+ch.offset
                                
                            # append tmp data to send_buffer
                            for i in range(len(data_tmp)):
                                send_buffer.append(data_tmp[i])
                        # print(f"channel {ch_index}, len send data {len(send_buffer)}")

                        if not self._flag_reset and self._next_spectrometer_index < len(self.channelDataContainer.channels[29].sync_timestamps):
                            sync_timestamp = self.channelDataContainer.channels[29].sync_timestamps[self._next_spectrometer_index]
                            if sync_timestamp <= self.channelDataContainer.channels[2].timestamps[2*self.index]:
                                send_data = np.float32(self.channelDataContainer.channels[29].spectra[self._next_spectrometer_index])
                                self.socketio.emit('update_device_replay', {'data': send_data.tolist(), 'device': "Spectrometer"}, namespace='/test')
                                self._next_spectrometer_index += 1
                        
                     # append movement and arce length data to send buffer
                    if self.model.mode == 0:
                        # add position status
                        send_buffer.append(self.model.dw_algorithm.position_status)
                        send_buffer.append(self.model.dw_algorithm.velocity_status)

                        # add pulsed info to send buffer
                        if (condition['PV1']!=np.nan):
                            send_buffer.append(condition['PV1'])
                        else:
                            send_buffer.append(0)
                        if (condition['PV2']!=np.nan):
                            send_buffer.append(condition['PV2'])
                        else:
                            send_buffer.append(0)
                        if (condition['PI1']!=np.nan):
                            send_buffer.append(condition['PI1'])
                        else:
                            send_buffer.append(0)
                        if (condition['PI2']!=np.nan):
                            send_buffer.append(condition['PI2'])
                        else:
                            send_buffer.append(0)
                        if (condition['PT1']!=np.nan):
                            send_buffer.append(condition['PT1'])
                        else:
                            send_buffer.append(0)
                        if (condition['PT2']!=np.nan):
                            send_buffer.append(condition['PT2'])
                        else:
                            send_buffer.append(0)
                        
                        # add zaxis and movmenet information
                        if (self.model.dw_algorithm.AVC_Touch!=np.nan):
                            send_buffer.append(self.model.dw_algorithm.AVC_Touch)
                        else:
                            send_buffer.append(0)
                        if (len(self.model.dw_algorithm.heat_input_list)>0):
                            send_buffer.append(self.model.dw_algorithm.heat_input_list[-1])
                        else:
                            send_buffer.append(0)
                        if (len(self.model.dw_algorithm.Z_axis_calib)>0):
                            send_buffer.append(self.model.dw_algorithm.Z_axis_calib[-1])
                        else: 
                            send_buffer.append(0)
                        if (len(self.model.dw_algorithm.movement_status)>0):
                            send_buffer.append(self.model.dw_algorithm.movement_status[-1])
                            send_buffer.append(self.model.dw_algorithm.Loc[-1])
                            send_buffer.append(self.model.dw_algorithm.velocity_list[-1]*60)
                        else:
                            send_buffer.append(0)
                            send_buffer.append(0)
                            send_buffer.append(0)
                            
                    # send data to client
                    send_data = np.asarray(send_buffer)
                    stop = time.time()
                    elapsed_time = stop-start;
                    send_data=np.nan_to_num(send_data)
                    if not self._flag_reset:
                        self.socketio.emit('update_data_replay', {'data': send_data.tolist()}, namespace='/test')
                    start = time.time()
                      
                except Exception as error:
                    print("Error in replay mode", error)
               
                # increment index
                self.index+=1
                
                # check if dataset is finished
                if (self.index>=self.nr_of_pakets):
                    print("STOP REPLAY !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                    self.index = 0
                    self._next_spectrometer_index = 0
                    self._replay_running.clear()
                    print("Dataset finished, stopping replay mode")
                    print("model ocal list: ", self.model.dw_stats.ocal_list)
                    
                    # reset dw_aglorithm
                    self.model.dw_algorithm.reset()
                    self.socketio.emit('replay_finished', {'data': 'success'}, namespace='/test')
                
                # sleep for defined time that decides the replay speed
                eventlet.sleep(0.04*1/self.replay_speed)
 
                
            eventlet.sleep(0.1) # to ensure yielding of the thread
            if self._flag_reset:
                self._flag_reset = False
                self.reset()
                
    def startReplay(self):
        print("Replay Thread: start replay")
        if (self.voltage_data is None or self.current_data is None):
            print("No data to replay")
            return
        else:
            # get nr of pakets for each channel, take smallest number
            print("start Replay")
            nr_of_pakets = []
            for i in range(self.loggerConfig.nr_of_channels-1):
                if (len(self.channelDataContainer.channels[i].data)>0 and self.channelDataContainer.channel_num_values[i]/2>0):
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
        if self._replay_running:
            self._replay_running.clear()
            self._flag_reset = True
            while self._flag_reset:
                eventlet.sleep(0.01)
        else:
            self.reset() # reset all buffers and all information
        
    def setReplaySpeed(self, speed):
        self.replay_speed = speed
        
    def load_data(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.index = 0
        self._next_spectrometer_index = 0
        self.index_oxygen = 0;
        
        with open(file_path,"rb") as file:
            data = file.read()
     
        num_bytes = len(data)
        
        start = time.time()
        self.channelDataContainer.runParsing(data,num_bytes)
        # self.channelDataContainer.syncChannels()
        stop = time.time()
        print("parse data took: ", stop-start)
        
        # scale data 
        
        ch = self.loggerConfig.channels[2]
        self.voltage_data= np.float32(self.channelDataContainer.channels[2].data)*ch.scale+ch.offset
        ch = self.loggerConfig.channels[3]
        self.current_data =np.float32(self.channelDataContainer.channels[3].data)*ch.scale+ch.offset
        if (self.model.mode==1):
            ch = self.loggerConfig.channels[15]
            self.tacho_data = np.float32(self.channelDataContainer.channels[15].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[11]
            self.motor_voltage = np.float32(self.channelDataContainer.channels[11].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[12]
            self.motor_current = np.float32(self.channelDataContainer.channels[12].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[9]
            self.endswitch = np.float32(self.channelDataContainer.channels[9].data)*ch.scale+ch.offset

        else:
            # load toothrack and z-axis data
            ch = self.loggerConfig.channels[4]
            self.toothrack_data =np.abs(np.float32(self.channelDataContainer.channels[4].data))
            ch = self.loggerConfig.channels[7]
            self.z_axis_data =np.abs(np.float32(self.channelDataContainer.channels[7].data)*ch.scale+ch.offset)
            ch = self.loggerConfig.channels[8]
            self.ground_data =np.abs(np.float32(self.channelDataContainer.channels[8].data)*ch.scale+ch.offset)

        self.spectrometer_data = self.channelDataContainer.channels[29]
                
        legal_data = self.channelDataContainer.checkLegality()
        channel_fs = self.channelDataContainer.getChannelFs();
        channel_fs[28]=5;
        print("channel fs: ", channel_fs)
        
        for i in range(self.loggerConfig.nr_of_channels): 
            self.loggerConfig.channels[i].fs = channel_fs[i];
            
        return legal_data, self.loggerConfig
    
    def load_data_old(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.channelDataContainer,legal_data=load_data_old(file_path)
        
        return legal_data
        
        
    def reset(self):
        self.index = 0
        self._next_spectrometer_index = 0
        self.index_oxygen = 0;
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
        self.motor_voltage = None
        self.motor_current = None
        self.endswitch = None
        self.tacho_data = None
        print("reset data")
          
    def stopThread(self):
        print("Bye from Replay Thread")
        self._stop_thread.set()
        # reset everything
        self.reset()
        
    def setLoggerConfig(self, loggerConfig):
        self.loggerConfig = loggerConfig
        
    
