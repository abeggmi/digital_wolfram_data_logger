import traceback
from threading import Event
import time 

# from DW_Model.model import DWSessionController
from DW_Controller.condition_tracker import ConditionTracker
from  scipy import signal
from DW_Controller.load_data import ChannelDataContainer, load_data_old
from DW_Controller.file_loader import FileBuffer
import numpy as np
import eventlet
from datetime import datetime

class ReplayThread():
    # constructor
    def __init__(self, model, socketio, loggerConfig, connection_id, namespace='/'):
        self.model = model          # model object: DWSessionController
        self._stop_thread = Event()
        self._replay_running = Event()
        self._load_buffering = Event()
        self._stop_load = Event()
        self._stop_thread.clear()
        self._replay_running.clear()
        self._overstep_index = 0
        self._overstep_buffer = 1000000  # minimum 30'000, in case of spectrum as first value - requires a full round of all channels to really work.
        self._buffer_step_size = 5 * self._overstep_buffer
        self._buffer_end = 0
        self._is_first_segment = True
        self.previous_segment_range = [None, None]
        self._flag_reset = False
        self.socketio = socketio
        self.namespace = namespace
        self.loggerConfig = loggerConfig
        self._target_connection = connection_id
        self._voltage_channel = 0
        self._current_channel = 1
        
        # condition tracker --> used to update client when conditions changeds
        self.conditionTracker = ConditionTracker(model,self.socketio, connection_id)
        
        # channel data container
        self.file_loader = FileBuffer()
        self.channelDataContainer = ChannelDataContainer(30)          # TODO will be replcaed as soon as channel data and device is streamed seperately. self.loggerConfig.nr_of_channels) #self.loggerConfig.nr_of_channels
        self.file_loader.set_channel_container(self.channelDataContainer)
        self.voltage_data = []
        self.current_data = []
        self.motor_voltage = []
        self.motor_current = []
        self.endswitch = []
        self.tacho_data = []
        self.toothrack_data = []
        self.z_axis_data = []
        self.ground_data = []

        self.spectrometer_data = []
        
        
        # parameters
        self.index = 0
        self._next_spectrometer_index = 0
        self.index_oxygen=0
        self._index_condition = 0
        self.replay_speed = 0.25

    @property
    def voltage_channel(self) -> int:
        return self._voltage_channel
    
    @voltage_channel.setter
    def voltage_channel(self, voltage_channel):
        self._voltage_channel = voltage_channel
        
    @property
    def current_channel(self) -> int:
        return self._current_channel
    
    @current_channel.setter
    def current_channel(self, current_channel):
        self._current_channel = current_channel
        
    def run(self):
        print("Hello from Replay Thread")
        condition = None
        sync_timestamp = None
        # initialize sync index for devices
        while not self._stop_thread.is_set():
            # reset orbital weld head location
            orb_loc = 0
            orb_loc_prev = 0
            while self._replay_running.is_set():
                                
                # reset buffers
                send_buffer=[]
                timestamp_of_channels= []
                timestamp_current = 0
                
                # Apply Algorithm to Data Chunks
                #offset = self.index*2000+i*1000 # HARDCODED!!
                #offset_400hz = self.index*20+i*10 # HARDCODED!!
                
                # offset = self.index*self.channelDataContainer.channel_num_values[2]/2*self.resample_factor+i*self.channelDataContainer.channel_num_values[2]
                try:
                    if self._index_condition < len(self.voltage_data):
                    
                        if (self.model.mode==1):
                        
                            
                            # run algo
                            condition = self.model.evaluateData(self.voltage_data[self._index_condition],self.current_data[self._index_condition],toothrack_data=None,z_axis_data=None,ground_data=None,motor_voltage=self.motor_voltage[self._index_condition],endswitch=self.endswitch[self._index_condition],tacho_data=self.tacho_data[self._index_condition])
                        
                            # get localisation
                            orb_loc = self.model.dw_algorithm.getLoc()
                            
                        else:
                            voltage_data = self.voltage_data[self._index_condition] if len(self.voltage_data) > 0 else None 
                            current_data = self.current_data[self._index_condition] if len(self.current_data) > 0 else None 
                            toothrack_data = self.toothrack_data[self._index_condition] if len(self.toothrack_data) > 0 else None
                            z_axis_data = self.z_axis_data[self._index_condition] if len(self.z_axis_data) > 0 else None 
                            ground_data = self.ground_data[self._index_condition] if len(self.ground_data) > 0 else None 
                            
                            condition = self.model.evaluateData(voltage_data,current_data, toothrack_data, z_axis_data, ground_data)                
                        self._index_condition += 1
                    
                        self.conditionTracker.add_condition(condition)
                        flag =self. conditionTracker.check_condition_changed()
                        if (flag):
                            print("condition for time: ", self.index*0.05, " : ", condition)
                            print("=====================================")
                    else:
                        print("STOP REPLAY !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
                        self.index = 0
                        self._next_spectrometer_index = 0
                        self._replay_running.clear()
                        print("Dataset finished, stopping replay mode")
                        print("model ocal list: ", self.model.dw_stats.ocal_list)
                        
                        # reset dw_aglorithm
                        self.model.dw_algorithm.reset()
                        
                        current_time = datetime.now()
                        formatted_time = current_time.strftime('%Y-%m-%d %H:%M:%S')
                        send_string = formatted_time + " " + "Replay finished"
                        self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._target_connection)
        
                        self.socketio.emit('replay_finished', {'data': 'success'}, namespace='/', to=self._target_connection)
                except Exception as error:
                    print("Error in replay algorithm: ", error, traceback.format_exc())
                        
                # send localisation to frontend
                if not self._flag_reset and (self.model.mode==1): # orbital mode
                    if (orb_loc!=orb_loc_prev):
                        orb_loc_prev = orb_loc
                        # print("send orb_loc: ", orb_loc)
                        self.socketio.emit('update_localisation', {'data': orb_loc}, namespace='/', to=self._target_connection)

                # Write Data To Send Buffer
                try:
                    # transform each channel with scale and offset and assign it directly to the send_buffer
                    for ch in self.loggerConfig.channels:
                        # obtain index
                        ch_index = ch.channel_index
                        # print("channel inded: ", ch_index)

                        # get nr of values that are posted in one round for this channel (0.05 is the send interval)
                        nr_of_values_ch= np.int32(np.round(0.05*ch.fs/ch.resample_factor,0))
                        
                        if (len(self.channelDataContainer.channels[ch_index].timestamps)>self.index and ch_index<28):
                            timestamp_of_channels.append(self.channelDataContainer.channels[ch_index].timestamps[self.index])

                            
                        if (ch_index==28):
                            data_tmp = np.float32(-1)
                            timestamp_current = np.mean(timestamp_of_channels)
                            # print("timestamp_current", timestamp_current)
                            
                            nr_of_values_ch = 1
                            if (len(self.channelDataContainer.channels[ch_index].timestamps)>self.index_oxygen):
                                timestamp_oxygen = self.channelDataContainer.channels[ch_index].timestamps[self.index_oxygen]
                                # print("timestamp oxygen: ", timestamp_oxygen)
                                if (abs(np.float32(timestamp_current)-np.float32(timestamp_oxygen))<250):
                                    
                                    # get oxygen valu
                                    upper, lower = self.channelDataContainer.channels[28].data.pop(0)
                                    if upper == -1 or lower == -1 or timestamp_oxygen == 0:
                                        upper = upper&0xFFFF
                                        lower = lower&0xFFFF
                                        combined_uint32 = (upper<<16)|lower
                                        data_tmp = np.float32(combined_uint32)/10000
                                    # print("oxygen value: ", data_tmp)
                                    self.index_oxygen+=1
                                    
                            send_buffer.append(data_tmp)
                        
                        # check if corresponding channel data is available in channelDataContainer
                        if (nr_of_values_ch>0 and ch_index<28 and len(self.channelDataContainer.channels[ch_index].data) > 1):
                            if ch_index == self.voltage_channel:
                                sync_timestamp = self.channelDataContainer.channels[self.voltage_channel].timestamps[self.index]
                            
                            # transform and downsample data as required
                            channel_data = np.array(np.float32(self.channelDataContainer.channels[ch_index].data.pop(0))).reshape(-1)*ch.scale+ch.offset
                            if (ch.resample_factor>1):
                                data_tmp = signal.decimate(channel_data, ch.resample_factor)
                            else:
                                data_tmp = channel_data
                            # append tmp data to send_buffer
                            send_buffer.extend(data_tmp)
                        # print(f"channel {ch_index}, len send data {len(send_buffer)}")
                        if not self._flag_reset and self._next_spectrometer_index < len(self.channelDataContainer.channels[29].sync_timestamps):
                            if len(self.channelDataContainer.channels[29].spectra) > 0 and self.channelDataContainer.channels[29].sync_timestamps[self._next_spectrometer_index] <= sync_timestamp:
                                send_data = np.float32(self.channelDataContainer.channels[29].spectra.pop(0))
                                self.socketio.emit('update_device_replay', {'data': send_data.tolist(), 'device': "Spectrometer"}, namespace='/', to=self._target_connection)
                                self._next_spectrometer_index += 1
                        if sync_timestamp is not None and self._buffer_end - self._overstep_buffer < sync_timestamp:  # less than 1 s remaining in buffer
                            self._load_buffering.set()
                        
                     # append movement and arc length data to send buffer
                    if self.model.mode == 0 and condition is not None:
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
                        if (len(self.model.dw_algorithm.z_axis_calib)>0):
                            send_buffer.append(self.model.dw_algorithm.z_axis_calib[-1])
                        else: 
                            send_buffer.append(0)
                        if (len(self.model.dw_algorithm.movement_status)>0):
                            send_buffer.append(self.model.dw_algorithm.movement_status[-1])
                            send_buffer.append(self.model.dw_algorithm.loc[-1])
                            send_buffer.append(self.model.dw_algorithm.velocity_list[-1]*60)
                        else:
                            send_buffer.append(0)
                            send_buffer.append(0)
                            send_buffer.append(0)
                            
                    # send data to client
                    try:
                        send_data = np.asarray(send_buffer)
                        send_data=np.nan_to_num(send_data)
                        if not self._flag_reset:
                            self.socketio.emit('update_data_replay', {'data': send_data.tolist()}, namespace='/', to=self._target_connection)
                    
                    except ValueError as e:
                        print(send_buffer)
                        print(traceback.format_exc())
                      
                except Exception as error:
                    print("Error in replay mode", traceback.format_exc())
               
                # increment index
                self.index+=1

                # sleep for defined time that decides the replay speed
                eventlet.sleep(0.04*1/self.replay_speed)
 
                
            eventlet.sleep(0.05) # to ensure yielding of the thread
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
            self._replay_running.set()
        
    def isReplayRunning(self):
        return self._replay_running.is_set()
        
    def stopReplay(self):
        self._replay_running.clear()
        
    def clearReplay(self):
        if self._replay_running.is_set():
            self._replay_running.clear()
            self._load_buffering.set()
            self._flag_reset = True
            while self._flag_reset:
                eventlet.sleep(0.01)
        else:
            self.reset()

        self._buffer_end = 0
        self.channelDataContainer.resetBuffers()
        self.file_loader.restart_file_load()
        self._is_first_segment = True
        self.previous_segment_range = [None, None]
        self._stop_load.clear()
        self._load_buffering.set()
        
    def setReplaySpeed(self, speed):
        self.replay_speed = float(speed)

    def load_data_buffered(self, file_path):
        self.clearReplay()
        self._stop_load.clear()
        self._is_first_segment = True
        self._buffer_end = 0
        self.file_loader.set_file(file_path)
        self.previous_segment_range = [None, None]
        while not self._stop_load.is_set() and not self.file_loader.loading_done:
            self._load_buffering.wait()
            self._buffer_end = self._buffer_end + self._buffer_step_size
            self.previous_segment_range = self.file_loader.load_segment(interval_start=self.previous_segment_range[1], timestamp_end=self._buffer_end, relative_time=self._is_first_segment)
            self._is_first_segment = False

            ch = self.loggerConfig.channels[self.voltage_channel]
            self.voltage_data= np.float32(self.channelDataContainer.channels[self.voltage_channel].data)*ch.scale+ch.offset
            ch = self.loggerConfig.channels[self.current_channel]
            self.current_data =np.float32(self.channelDataContainer.channels[self.current_channel].data)*ch.scale+ch.offset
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
            
            self._index_condition = 0

            self._load_buffering.clear()
        
    def load_data(self, file_path):

        self.index = 0
        self._next_spectrometer_index = 0
        self.index_oxygen = 0
        
        with open(file_path,"rb") as file:
            data = file.read()
     
        num_bytes = len(data)
        
        start = time.time()
        self.channelDataContainer.runParsing(data,num_bytes)
        # self.channelDataContainer.syncChannels()
        stop = time.time()
        print("parse data took: ", stop-start)
        
        # scale data 
        
        ch = self.loggerConfig.channels[self.voltage_channel]
        self.voltage_data= np.float32(self.channelDataContainer.channels[self.voltage_channel].data)*ch.scale+ch.offset
        ch = self.loggerConfig.channels[self.current_channel]
        self.current_data =np.float32(self.channelDataContainer.channels[self.current_channel].data)*ch.scale+ch.offset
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
        channel_fs = self.channelDataContainer.getChannelFs()
        channel_fs[28]=5
        print("channel fs: ", channel_fs)
        
        for i in range(self.loggerConfig.nr_of_channels): 
            self.loggerConfig.channels[i].fs = channel_fs[i]
            
        return legal_data, self.loggerConfig
    
    def load_data_old(self, file_path):
        
        self.channelDataContainer.resetBuffers()
        self.channelDataContainer,legal_data=load_data_old(file_path)
        
        return legal_data
        
        
    def reset(self):
        self.index = 0
        self._buffer_end = 0
        self._next_spectrometer_index = 0
        self.index_oxygen = 0
        self._index_condition = 0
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
        self._replay_running.clear()
        # reset everything
        self.reset()

    def stop_buffered_load(self):
        self._stop_load.set()
        self._load_buffering.set()
        
    def setLoggerConfig(self, loggerConfig):
        self.loggerConfig = loggerConfig
        
    
