from threading import Thread
from threading import Event
import time 
from flask_socketio import SocketIO, emit
import eventlet
from load_data import ChannelDataContainer
from DW_Classes.DW_Condition_Classes import DataHandler
from condition_tracker import ConditionTracker
import socket
import numpy as np
import scipy.signal as signal

class LiveThread():
    # constructor
    def __init__(self ,socketio, namespace='/test'):
       
        self._run_measurement = Event()
        self._stop_thread = Event()
        self._stop_thread.clear()
        self._run_measurement.clear()
        self.socketio = socketio
        self.namespace = namespace
        
        # data container used for condition finding
        self.conditionFinder = DataHandler()
        self.conditionTracker = ConditionTracker(self.socketio)
        self.channelDataContainer = ChannelDataContainer()
        
        # start UDP socket
        UDP_IP = "127.0.0.1"
        UDP_PORT = 5006
        self.sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.sock.bind((UDP_IP,UDP_PORT))
        
        self.rec_array_size = 6000 # size of udp reception array
        self.nr_of_receptions = 0;
        self.k = 0;
        self.resample_factor = 4;
        # scaling for channels
        self.ch2_scaling = 1000/2.89
        self.ch3_scaling = 512.8
        self.ch2_intercept = 0.4935
        self.ch3_intercept = 0
        self.adc_scaling = 25000

        
        
    def run(self):
        print("Hello from Live Thread")
        send_data = np.zeros(1080,dtype=np.float32);
        start = 0
        stop = 0
        elapsed_times = np.zeros(100)
        index_e = 0;
        while not self._stop_thread.is_set():

            while self._run_measurement.is_set():
                # receive data udp data
                
                data, addr = self.sock.recvfrom(self.rec_array_size)
                
                #parse data
                self.channelDataContainer.runParsing(data, 4122)
                self.nr_of_receptions+=1;

                # get voltage and current data
                voltage_data = (np.float32(self.channelDataContainer.dataCH2)/self.adc_scaling-self.ch2_intercept)*self.ch2_scaling
                current_data = (np.float32(self.channelDataContainer.dataCH3)/self.adc_scaling-self.ch3_intercept)*self.ch3_scaling
                
                # condition finding
                try:
                    condition = self.conditionFinder.run(voltage_data, current_data)
                    self.conditionTracker.add_condition(condition)
                    flag = self.conditionTracker.check_condition_changed()
                    if (flag):
                        print("condition for time: ", self.nr_of_receptions*0.05, " : ", condition)
                        print("=====================================")
                except:
                    print("Error in condition tracker")
                    
                # data preparation to send to client



                
                if (self.k==0):
                    # SKALIERUNG
                    if (len(voltage_data)==1000):
                        send_data[0:250]=signal.decimate(voltage_data, self.resample_factor);
                    if (len(current_data)==1000):
                        send_data[500:750]=signal.decimate(current_data, self.resample_factor);
                    
                    if (len(self.channelDataContainer.dataCH1)==10):
                        send_data[1000:1010]=np.float32(self.channelDataContainer.dataCH1)/2500;
                    if (len(self.channelDataContainer.dataCH4)==10):
                        send_data[1020:1030]=np.float32(self.channelDataContainer.dataCH4)/2500;
                    if (len(self.channelDataContainer.dataCH0)==10):
                        send_data[1040:1050]=np.float32(self.channelDataContainer.dataCH0)/2500;
                    
                    if (len(self.channelDataContainer.dataCH7)==10):
                        send_data[1060:1070]=np.float32(self.channelDataContainer.dataCH7)/2500;
                    self.k+=1;
                elif (self.k==1):
                    # SKALIERUNG

                    if (len(voltage_data)==1000):
                        send_data[250:500]=signal.decimate(voltage_data, self.resample_factor);
                    if (len(current_data)==1000):
                        send_data[750:1000]=signal.decimate(current_data,self.resample_factor);
                    if (len(self.channelDataContainer.dataCH1)==10):
                        send_data[1010:1020]=np.float32(self.channelDataContainer.dataCH1)/2500;
                    if (len(self.channelDataContainer.dataCH4)==10):
                        send_data[1030:1040]=np.float32(self.channelDataContainer.dataCH4)/2500;
                    if (len(self.channelDataContainer.dataCH0)==10):
                        send_data[1050:1060]=np.float32(self.channelDataContainer.dataCH0)/2500;
                    if (len(self.channelDataContainer.dataCH7)==10):
                        send_data[1070:1080]=np.float32(self.channelDataContainer.dataCH7)/2500;
                    self.k=0;

                    # send data to client
                    stop = time.time()


                    elapsed_times[index_e]=stop-start
                    index_e +=1;

                    if (index_e>=100):
                        index_e = 0;
                        print("elapsed time: ", np.mean(elapsed_times))
                        

                    start = time.time()
                    self.socketio.emit('update_data', {'data': send_data.tolist()}, namespace='/test')
                eventlet.sleep(0.002)
                        
            eventlet.sleep(0.05)
                
    def startMeasurement(self):
        print("Live Thread: start measurement")
        # reset everything that is necessary
        self._run_measurement.set()
        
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
        self.conditionFinder = DataHandler()
        self.conditionTracker.reset_conditions()
        self.channelDataContainer.resetBuffers()


    def stopThread(self):
        print("Live Thread: stop run")
        self._stop_thread.set()