import socket
import struct
import threading
import time
import traceback

import numpy as np
import scipy.signal as signal

from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.condition_tracker import ConditionTracker

"""
JetsonClient - TCP client for communication with SPS server.

ToDos:
- data stream reception
"""

class JCClient:  # Jetson Client
    # Struct formats
    JC_HEADER_FMT = "<4H 2I"       # 16 bytes
    JC_INFO_FMT = "<256s I i"      # 264 bytes
    JC_COMMAND_FMT = "<80s I i"    # 92 bytes
    JC_ACK_FMT = "<I"          # 4 bytes

    JC_HEADER_SIZE = struct.calcsize(JC_HEADER_FMT)
    JC_INFO_SIZE = struct.calcsize(JC_INFO_FMT)
    JC_COMMAND_SIZE = struct.calcsize(JC_COMMAND_FMT)
    JC_ACK_SIZE = struct.calcsize(JC_ACK_FMT)

    controlSequence = [60314, 63581, 8974, 24314]
    running = False
    # flag that indicates if a command was successfully not only received but also executed
    commandSuccess = 0

    # reception flags: ToDo: better handling of received data
    blReceiveInfo = False
    blReceiveData = False
    blReceiveACK = False

    binaryFile = None

    def __init__(self, model, socketio, loggerConfig, namespace='/'):
        self.sock = None
        self.connected = False
        self.lock = threading.Lock()
        self.monitor_thread = None
        self.host = None
        self.port = None
        self.reconnect_delay = 0

        self.channelReady = []
        self.measurementRunning = False
        self.recipeNr = 1
        self.filename = ""

        self.model = model  # model object: DWSessionController
        self.socketio = socketio
        self.namespace = namespace
        self.setLoggerConfig(loggerConfig)
        self.mode = 0                # 0: normal, 1: orbital
        self.conditionTracker = ConditionTracker( model, self.socketio)
        self.channelDataContainer = ChannelDataContainer(30)          # TODO will be replcaed as soon as channel dataa and device is streamed seperately. self.loggerConfig.nr_of_channels) #self.loggerConfig.nr_of_channels
        self.nr_of_receptions = 0
        self.resample_factor = 4
        

    def set_socket_options(self, host="10.10.11.100", port=22001, reconnect_delay=5):
        self.host = host
        self.port = port
        self.reconnect_delay = reconnect_delay

    def reset(self):
        self.nr_of_receptions=0
        self.model.dw_algorithm.reset()
        # self.conditionFinder = DataHandler()
        self.conditionTracker.reset_conditions()
        self.channelDataContainer.resetBuffers()

    def setLoggerConfig(self, loggerConfig):
        self.loggerConfig = loggerConfig

    def open_binary_file(self):
        """Open a binary file for writing data stream"""
        self.binaryFile = open(self.filename, "ab")   # append mode
        print(f"[FILE] Opened binary file: {self.filename}")

    def close_binary_file(self):
        """Close binary file if open"""
        if self.binaryFile:
            self.binaryFile.close()
            print("[FILE] Closed binary file")
            self.binaryFile = None
    

    # --- Connection management ---
    def connect(self, host=None, port=None):
        if host:
            self.host = host
        if port:
            self.port = port
        with self.lock:
            if self.sock:  # already connected
                return
            try:
                # Bind to a fixed local IP and port
                local_ip = "0.0.0.0"   # or your specific local interface IP
                local_port = 51234     # your chosen port

                print(f"Trying to connect to Host {self.host} on port {self.port}")
                
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                # self.sock.bind((local_ip, local_port))
                self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # 
                self.sock.settimeout(5)  # small timeout
                self.sock.connect((self.host, self.port))
                self.sock.settimeout(1)  # back to blocking
                self.connected = True
                self.running = False
                print(f"Connected to {self.host}:{self.port}")

                # After client.connect()
                local_ip, local_port = self.sock.getsockname()
                print(f"Client is using IP {local_ip} and port {local_port}")

                remote_ip, remote_port = self.sock.getpeername()
                print(f"Connected to server {remote_ip} on port {remote_port}")

                # Start receiving thread
                threading.Thread(target=self.receive_loop, daemon=True).start()

            except Exception as e:
                print(f"[ERROR] Connection failed: {e}")
                self.sock = None
                self.connected = False

        return self.connected

    def close(self):
        with self.lock:
            self.connected = False
            if self.sock:
                try:
                    self.sock.shutdown(socket.SHUT_RDWR)
                except Exception:
                    print("Socket shutdown failed or socket already closed")
                self.sock.close()
                self.sock = None
            print("Connection closed")

        return self.connected

    def reconnect(self):
        self.close()
        while not self.connected:
            print(f"[INFO] Attempting reconnect in {self.reconnect_delay}s...")
            time.sleep(self.reconnect_delay)
            self.connect()

    def monitor_connection(self):
        """Background thread: periodically checks connection health"""
        while True:
            if not self.connected:
                self.reconnect()
            time.sleep(2)

    # --- Header parsing, creation, etc. ---
    def parse_header(self, data: bytes):
        if len(data) != self.JC_HEADER_SIZE:
            raise ValueError(f"Header must be {self.JC_HEADER_SIZE} bytes, got {len(data)}")

        control1, control2, control3, control4, package_id, size_of_data = struct.unpack(self.JC_HEADER_FMT, data)
        return {
            "controlSequence": (control1, control2, control3, control4),
            "packageID": package_id,
            "sizeOfData": size_of_data
        }

    def parse_info(self, data: bytes):
        if len(data) != self.JC_INFO_SIZE:
            raise ValueError(f"JCInformation must be {self.JC_INFO_SIZE} bytes, got {len(data)}")

        channel_ready, measurement_running, recipe_nr = struct.unpack(self.JC_INFO_FMT, data)
        return {
            "channelReady": channel_ready,
            "measurementRunning": measurement_running,
            "recipeNr": recipe_nr
        }

    def create_header(self, control_sequence, package_id, size_of_data):
        return struct.pack(self.JC_HEADER_FMT, *control_sequence, package_id, size_of_data)

    def create_info(self, channel_ready, measurement_running, recipe_nr):
        return struct.pack(self.JC_INFO_FMT, channel_ready, measurement_running, recipe_nr)

    def create_command(self, text, start_stop_measurement, recipe_nr):
        text_bytes = text.encode("ascii")[:80]
        text_bytes = text_bytes.ljust(80, b"\x00")
        return struct.pack(self.JC_COMMAND_FMT, text_bytes, start_stop_measurement, recipe_nr)

    def recv_exact(self, size):
        data = b""
        while len(data) < size:
            try:
                chunk = self.sock.recv(size - len(data))
            except Exception as e:
                raise ConnectionError(f"Receive failed: {e}")
            if not chunk:
                raise ConnectionError("Socket closed by server")
            data += chunk
        return data

    # --- Sending ---
    def safe_send(self, data: bytes):
        try:
            with self.lock:
                if self.sock:
                    self.sock.sendall(data)
                else:
                    raise ConnectionError("Socket not connected")
        except Exception as e:
            print(f"[ERROR] Send failed: {e}")
            self.connected = False   # <-- mark disconnected
            self.connected = False
            self.close()
            # self.reconnect()

    def send_info(self, control_sequence, package_id, channel_ready, measurement_running, recipe_nr):
        header = self.create_header(control_sequence, package_id, self.JC_INFO_SIZE)
        info = self.create_info(channel_ready, measurement_running, recipe_nr)
        self.safe_send(header + info)
        print(f"[SEND] Sent JCInformation: packageID={package_id}, recipe={recipe_nr}")

    def send_command(self, control_sequence, package_id, text, start_stop_measurement, recipe_nr):
        header = self.create_header(control_sequence, package_id, self.JC_COMMAND_SIZE)
        cmd = self.create_command(text, start_stop_measurement, recipe_nr)
        self.safe_send(header + cmd)
        print(f"[SEND] Sent JCCommand: packageID={package_id}, text='{text}'")

    def start_measurement(self):
        header = self.create_header(self.controlSequence, 201, self.JC_COMMAND_SIZE)
        cmd = self.create_command(self.filename, 1, 0)
        self.safe_send(header + cmd)
        print("[SEND] Start measurement command sent")
        self.running = True

    def stop_measurement(self):
        header = self.create_header(self.controlSequence, 201, self.JC_COMMAND_SIZE)
        cmd = self.create_command("Stop Measurement", 0, 0)
        self.safe_send(header + cmd)
        print("[SEND] Stop measurement command sent")
        self.running= False

    def query_info(self):
        header = self.create_header(self.controlSequence, 101, 0)
        self.safe_send(header)
        print(f"[SEND] Queried JCInformation: packageID={101}")

    def set_recipe(self, recipe_nr):
        header = self.create_header(self.controlSequence, 203, self.JC_COMMAND_SIZE)
        cmd = self.create_command("set recipe", 0, recipe_nr)
        self.safe_send(header + cmd)
        print(f"[SEND] Set recipe command sent: packageID={203}, recipeNr={recipe_nr}")

    def on_connection_state_change(self, new_state):
        self.socketio.emit('update_connection_status', {'message': new_state.value}, namespace='/')

    # --- Receiving loop ---
    def receive_loop(self):
        while self.connected:
            try:
                if self.sock is not None:
                    try: 
                        data_stream = self.sock.recv(4096)
                    except socket.timeout:
                        continue  # no data received, loop again
                    if not data_stream:
                        raise ConnectionError("Socket closed by server")

                    data_len = len(data_stream)
                    parse_index = 0
                    print("[RECEIVE] Received raw data len:", data_len)

                    while parse_index < data_len:
                        if parse_index > 0:
                            print("[WARNING] More than one package found at once!")
                        data = data_stream[parse_index:]
                        idx = data.find(struct.pack("<4H", *self.controlSequence))
                        if idx == -1:
                            print("[RECEIVE] Control sequence not found, skipping")
                            parse_index = data_len
                            continue

                        if len(data) >= self.JC_HEADER_SIZE:
                            header = self.parse_header(data[:self.JC_HEADER_SIZE])
                            package_id = header["packageID"]
                            size_of_data = header["sizeOfData"]
                            print(f"[RECEIVE] Header: packageID={package_id}, sizeOfData={size_of_data}")

                            if (package_id // 100) % 10 == 1:
                                print("[RECEIVE] JCInformation received, parsing...")
                                info = self.parse_info(data[self.JC_HEADER_SIZE:self.JC_HEADER_SIZE + self.JC_INFO_SIZE])
                                parse_index += self.JC_HEADER_SIZE + self.JC_INFO_SIZE
                                channelInfo = info['channelReady']
                                print(f"[RECEIVE] JCInformation: channelReady[0:4]={channelInfo[0:5]}, spectrometer ready: {channelInfo[100]}, "
                                    f"measurementRunning={info['measurementRunning']}, recipeNr={info['recipeNr']}")
                                self.channelReady = info['channelReady']
                                self.measurementRunning = info['measurementRunning'] 
                                self.recipeNr = info['recipeNr']
                                self.blReceiveInfo = True
                            elif (package_id // 100) % 10 == 2:
                                self.blReceiveACK = True
                                if package_id == 202 or package_id == 203 or package_id == 204:
                                    
                                    if (size_of_data == self.JC_ACK_SIZE):

                                        self.commandSuccess = struct.unpack(self.JC_ACK_FMT, data[self.JC_HEADER_SIZE:self.JC_HEADER_SIZE + self.JC_ACK_SIZE])[0]
                                        parse_index += self.JC_HEADER_SIZE + self.JC_ACK_SIZE
                                        print(f"[RECEIVE] JCCommand execution status: {self.commandSuccess}")
                                        print("[RECEIVE] JCCommand acknowledgment received")

                            elif (package_id ==401):
                                print("[RECEIVE] Data stream package received")
                                # evaluate how many bytes are still expected
                                n = len(data)-self.JC_HEADER_SIZE
                                payload = data[self.JC_HEADER_SIZE:]
                                bytes_expected = size_of_data - n
                                print(f"[RECEIVE] Data stream: received {n} bytes, expecting {bytes_expected} more bytes")
                                if bytes_expected > 0:
                                    more_data = self.recv_exact(bytes_expected)
                                    print(f"[RECEIVE] Data stream: received additional {len(more_data)} bytes")
                                    payload += more_data

                                parse_index += self.JC_HEADER_SIZE + n

                                # --- write to file if open ---
                                if self.binaryFile:
                                    self.binaryFile.write(payload)
                                    self.binaryFile.flush()  # ensure it goes to disk
                                    print(f"[FILE] Wrote {len(payload)} bytes to binary file")

                                # TODO: parse data stream
                                self.blReceiveData = True
                                self._parse_data(payload)


                            else:
                                print(f"[RECEIVE] Unexpected packageID: {package_id}, skipping")

            except Exception as e:
                print(f"[ERROR] Receive loop error: {e}")
                self.connected = False   # <-- mark disconnected
                self.close()
                # self.reconnect()
                break

            time.sleep(0.01)  # prevent tight loop


    def _parse_data(self, data: bytes):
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
                    
                    try: 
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
                                    if (not(self.channelDataContainer.channels[28].data[n]==-1 and self.channelDataContainer.channels[28].data[n+1]==-1 and self.channelDataContainer.channels[28].timestamps[n]==0)):
                                        upper = self.channelDataContainer.channels[28].data[n]&0xFFFF;
                                        lower = self.channelDataContainer.channels[28].data[n+1]&0xFFFF;
    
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
                                    send_buffer.extend(data_tmp)
                                    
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

                        # get voltage data
                        ch = self.loggerConfig.channels[0]
                        nr_of_values = np.int32(0.025*ch.fs);
                        voltage_data = np.float32(self.channelDataContainer.channels[0].data[:nr_of_values])*ch.scale+ch.offset
                        
                        # get current data
                        ch = self.loggerConfig.channels[1]
                        nr_of_values = np.int32(0.025*ch.fs);
                        current_data = np.float32(self.channelDataContainer.channels[1].data[:nr_of_values])*ch.scale+ch.offset
        
                        # get motor voltage data
                        ch = self.loggerConfig.channels[11]
                        nr_of_values = np.int32(0.025*ch.fs);
                        motor_voltage = np.float32(self.channelDataContainer.channels[11].data[:nr_of_values])*ch.scale+ch.offset
                        
                        # get motor current data
                        ch = self.loggerConfig.channels[12]
                        nr_of_values = np.int32(0.025*ch.fs);
                        motor_current = np.float32(self.channelDataContainer.channels[12].data[:nr_of_values])*ch.scale+ch.offset
                        
                        # get tacho data
                        ch = self.loggerConfig.channels[15]
                        nr_of_values = np.int32(0.025*ch.fs);
                        tacho_data = np.float32(self.channelDataContainer.channels[15].data[:nr_of_values])*ch.scale+ch.offset
                        
                        # get endswitch data
                        ch = self.loggerConfig.channels[9]
                        nr_of_values = np.int32(0.025*ch.fs);
                        endswitch = np.float32(self.channelDataContainer.channels[9].data[:nr_of_values])*ch.scale+ch.offset
                        
                        # get toothrack data
                        ch = self.loggerConfig.channels[4]
                        nr_of_values = np.int32(0.025*ch.fs);
                        toothrack_data = np.float32(self.channelDataContainer.channels[4].data[:nr_of_values]);
                        
                        # get z_axis data
                        ch = self.loggerConfig.channels[7]
                        nr_of_values = np.int32(0.025*ch.fs);
                        z_axis_data = np.float32(self.channelDataContainer.channels[7].data[:nr_of_values])*ch.scale+ch.offset

                        # get the z axis ground reference
                        ch = self.loggerConfig.channels[8]
                        nr_of_values = np.int32(0.025*ch.fs);
                        ground_data = np.float32(self.channelDataContainer.channels[8].data[:nr_of_values])*ch.scale+ch.offset
                        
                        self.channelDataContainer.resetBuffers()         
                            
                    except Exception as error:
                        print("error in sending: ", error)  
                        self.channelDataContainer.resetBuffers()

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
