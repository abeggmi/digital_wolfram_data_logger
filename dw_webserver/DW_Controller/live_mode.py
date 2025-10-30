from threading import Thread
from threading import Event
import time
import traceback
from flask_socketio import SocketIO, emit
import eventlet
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.condition_tracker import ConditionTracker
from DW_Model.dw_session_controller import DWSessionController
import socket
import numpy as np
import scipy.signal as signal

class LiveThread():
    # constructor
    def __init__(self ,model,socketio, loggerConfig,namespace='/'):
       
        self.model = model              # model object: DWSessionController
        self._run_measurement = Event()
        self._stop_thread = Event()
        self._stop_thread.clear()
        self._run_measurement.clear()
        self.socketio = socketio
        self.namespace = namespace
        self.loggerConfig = loggerConfig
        self.mode = 0                # 0: normal, 1: orbital
        
        # data container used for condition finding
        # self.conditionFinder = DataHandler()
        self.conditionTracker = ConditionTracker( model,self.socketio)
        
        self.channelDataContainer = ChannelDataContainer(30)          # TODO will be replcaed as soon as channel dataa and device is streamed seperately. self.loggerConfig.nr_of_channels) #self.loggerConfig.nr_of_channels
        
        # start UDP socket
        UDP_IP = "127.0.0.1"
        UDP_PORT = 5006
        self.sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.sock.bind((UDP_IP,UDP_PORT))
        
        self.rec_array_size = 18419 # TODO: set proper size of udp reception array
        self.nr_of_receptions = 0;
        self.k = 0;
        self.resample_factor = 4;
    
        self.setLoggerConfig(loggerConfig)
        
    def run(self):
        print("Hello from Live Thread")
        send_buffer = []
        send_data = []
        condition = None
        
        
        while not self._stop_thread.is_set():
            # reset orbital weld head location
            orb_loc = 0
            orb_loc_prev = 0
            while self._run_measurement.is_set():
                
                # receive data udp data
                try: 
                    data, addr = self.sock.recvfrom(self.rec_array_size)
                except Exception as error:
                    print("error in receive udp: ", error)

                print("lenegth of received data: ", len(data))

                
                # parse data
                try:
                    device_flag = self.channelDataContainer.runParsing(data, len(data))
                except Exception as error:
                    print("error in parse data: ", error)

                if device_flag == 1:
                    send_data = np.float32(self.channelDataContainer.channels[29].spectra[-1])  # TODO: HARDCODED! Implement proper detection of different devices
                    self.socketio.emit('update_device', {'data': send_data.tolist(), 'device': "Spectrometer"}, namespace='/')
                else:
                
                    self.nr_of_receptions+=1;
                    
                    # reset voltage and current data
                    voltage_data = []
                    current_data = []
                    motor_voltage = []
                    motor_current = []
                    tacho_data = []
                    endswitch = []
                    oxygen_values = []
                    toothrack_data = []
                    z_axis_data = []
                    ground_data = []
                    
                    # every second time, send prepared data to client
                    try: 
                        if self.k ==1:
                            
                            # reset send buffer 
                            send_buffer = []
                            # transform each channel with scale and offset and assign it directly to the send_buffer
                            for ch in self.loggerConfig.channels:
                                # obtain index
                                index = ch.channel_index
                                # get nr of values for this channel
                                nr_of_values_ch= np.int32(0.05*ch.fs/ch.resample_factor)
                                
                                
                                if (index==28):
                                    
                                    nr_of_oxygen_values = len(self.channelDataContainer.channels[index].data)//2
                                    data_tmp = np.float32(-1);
                                    for n in range(nr_of_oxygen_values):
                                        # check legality of value
                                        if (not(self.channelDataContainer.channels[28].data[2*n]==-1 and self.channelDataContainer.channels[28].data[2*n+1]==-1 and self.channelDataContainer.channels[28].timestamps[n]==0)):
                                            upper = self.channelDataContainer.channels[28].data[2*n]&0xFFFF;
                                            lower = self.channelDataContainer.channels[28].data[2*n+1]&0xFFFF;
        
                                            combined_uint32 = (upper<<16)|lower;
                                            data_tmp = np.float32(combined_uint32)/10000;
                                            # send_buffer.append(np.float32(combined_uint32)/10000);
                                            # print("oxygen value: ", data_tmp)
                                            break;
                                        # else:
                                            
                                            # print("illegal oxygen value")
                                    # print("append for channel: ", index)
                                    send_buffer.append(data_tmp);
                                    # nr_of_values_ch = 4;
                                
                                # check if corresponding channel data is available in channelDataContainer
                                if index != 29:  # TODO: Replace with exclusion for all device indices / Exclude device channels from loggerConfig
                                    if (nr_of_values_ch>0 and np.int32(len(self.channelDataContainer.channels[index].data)/ch.resample_factor)==nr_of_values_ch):
                                        
                                        # transform and downsample data as required
                                        if (index!=28):
                                            if (ch.resample_factor>1):
                                                data_tmp = signal.decimate(np.float32(self.channelDataContainer.channels[index].data)*ch.scale+ch.offset, self.resample_factor);
                                            else:
                                                data_tmp = np.float32(self.channelDataContainer.channels[index].data)*ch.scale+ch.offset
                                            
                                        # append tmp data to send_buffer
                                        for i in range(len(data_tmp)):
                                            send_buffer.append(data_tmp[i])
                                            # print("append for channel: ", index)
                                        
                                    else:
                                        if (nr_of_values_ch>0):
                                            pass
                                            # print("Error: invalid nr of values for channel ", index)
                                            # print("nr of values measured: ", np.int32(len(self.channelDataContainer.channels[index].data)/ch.resample_factor))
                                            # print("nr_of_values_ch: ", nr_of_values_ch)
                                            # print("len data receive: ", len(data))
                                            # if (nr_of_values_ch>0):
                                        
                                        
                            # send data to client
                            # send_data = np.asarray(send_buffer)
                            # self.socketio.emit('update_data', {'data': send_data.tolist()}, namespace='/')
                        data_indices = [self.k * nr_of_values, (self.k+1) * nr_of_values]
                        
                        
                        # get voltage data
                        ch = self.loggerConfig.channels[2]
                        nr_of_values = np.int32(0.025*ch.fs);
                        voltage_data = np.float32(self.channelDataContainer.channels[2].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
                        
                        # get current data
                        ch = self.loggerConfig.channels[3]
                        nr_of_values = np.int32(0.025*ch.fs);
                        current_data = np.float32(self.channelDataContainer.channels[3].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
        
                        # get motor voltage data
                        ch = self.loggerConfig.channels[11]
                        nr_of_values = np.int32(0.025*ch.fs);
                        motor_voltage = np.float32(self.channelDataContainer.channels[11].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
                        
                        # get motor current data
                        ch = self.loggerConfig.channels[12]
                        nr_of_values = np.int32(0.025*ch.fs);
                        motor_current = np.float32(self.channelDataContainer.channels[12].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
                        
                        # get tacho data
                        ch = self.loggerConfig.channels[15]
                        nr_of_values = np.int32(0.025*ch.fs);
                        tacho_data = np.float32(self.channelDataContainer.channels[15].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
                        
                        # get endswitch data
                        ch = self.loggerConfig.channels[9]
                        nr_of_values = np.int32(0.025*ch.fs);
                        endswitch = np.float32(self.channelDataContainer.channels[9].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
                        
                        # get toothrack data
                        ch = self.loggerConfig.channels[4]
                        nr_of_values = np.int32(0.025*ch.fs);
                        toothrack_data = np.float32(self.channelDataContainer.channels[4].data[data_indices[0]:data_indices[1]]);
                        
                        # get z_axis data
                        ch = self.loggerConfig.channels[7]
                        nr_of_values = np.int32(0.025*ch.fs);
                        z_axis_data = np.float32(self.channelDataContainer.channels[7].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset

                        # get the z axis ground reference
                        ch = self.loggerConfig.channels[8]
                        nr_of_values = np.int32(0.025*ch.fs);
                        ground_data = np.float32(self.channelDataContainer.channels[8].data[data_indices[0]:data_indices[1]])*ch.scale+ch.offset
                        
                        if self.k == 1:
                            # reset channelDataContainer
                            self.channelDataContainer.resetBuffers()
                            self.k = 0
                        else:
                            self.k = 1            
                            
                    except Exception as error:
                        print("error in sending: ", error)  
                        self.channelDataContainer.resetBuffers()
                        self.k = 0;

                    # condition finding
                    try:
                        if (self.model.mode == 0):
                            condition = self.model.evaluateData(voltage_data, current_data, toothrack_data,z_axis_data, ground_data)
                        elif (self.model.mode == 1):
                            condition = self.model.evaluateData(voltage_data, current_data, motor_voltage, endswitch, tacho_data)
                            # get localisaion
                            orb_loc = self.model.dw_algorithm.getLoc()
                            if (orb_loc!=orb_loc_prev):
                                orb_loc_prev = orb_loc
                                self.socketio.emit('update_localisation_live', {'data': orb_loc}, namespace='/')
                                # print("Orbital Weld Head Location: ", orb_loc)
                            
                        self.conditionTracker.add_condition(condition)
                        flag = self.conditionTracker.check_condition_changed()
                        if (flag):
                            print("condition for t ime: ", self.nr_of_receptions*0.025, " : ", condition)
                            print("=====================================")
                    except Exception as error:
                        print("Error in condition tracker", error, traceback.format_exc())
                        
                    # append other information and send to client
                    if (self.k==1):
                        # add zAxis and movement information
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
                            if (len(self.model.dw_algorithm.z_axis_calib)>0):
                                send_buffer.append(self.model.dw_algorithm.z_axis_calib[-1])
                            else: 
                                send_buffer.append(0)
                            if (len(self.model.dw_algorithm.movement_status)>0):
                                send_buffer.append(self.model.dw_algorithm.movement_status[-1])
                            else:
                                send_buffer.append(0)
                            if (len(self.model.dw_algorithm.loc)>0):
                                send_buffer.append(self.model.dw_algorithm.loc[-1])
                            else:
                                send_buffer.append(0)
                            if (len(self.model.dw_algorithm.velocity_list)>0):
                                send_buffer.append(self.model.dw_algorithm.velocity_list[-1]*60)
                            else:
                                send_buffer.append(0)

                        
                        # send data to client
                        send_data = np.asarray(send_buffer)
                        self.socketio.emit('update_data', {'data': send_data.tolist()}, namespace='/')
                    
                    eventlet.sleep(0.002)
                        
            eventlet.sleep(0.05)
                
    def startMeasurement(self):
        print("Live Thread: start measurement")
        # reset everything that is necessary
        try: 
            self._run_measurement.set()
        except Exception as error:
            print("start measurement fail", error)
    def stopMeasurement(self):
        print("Live Thread: stop measurement")
        self._run_measurement.clear()
        eventlet.sleep(0.1)
        self.reset()
        
    def isMeasurementRunning(self):
        return self._run_measurement.is_set()
    
    def reset(self):
        self.k = 0
        self.nr_of_receptions=0
        self.model.dw_algorithm.reset()
        # self.conditionFinder = DataHandler()
        self.conditionTracker.reset_conditions()
        self.channelDataContainer.resetBuffers()


    def stopThread(self):
        print("Live Thread: stop run")
        self._stop_thread.set()
        
    def setLoggerConfig(self, loggerConfig):
        self.loggerConfig = loggerConfig
    