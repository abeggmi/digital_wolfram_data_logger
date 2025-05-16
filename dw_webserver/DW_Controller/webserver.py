import eventlet

import os
from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
from sqlalchemy.orm import scoped_session, sessionmaker
import socket
from .database.data_controller import DataController
from .database.session import Session
from .database.role import Role
from DW_Controller.live_mode import LiveThread
from DW_Controller.replay_mode import ReplayThread
from DW_Controller.overview_mode import OverviewMode
from DW_Controller.database.base import Base
import os
import time, datetime
from DW_Controller.load_data import file_created_before
import psutil, shutil
import toml
from DW_Controller.logger_config import LoggerConfig
from DW_Controller.logger_specification import LoggerSpecification
import re

class SocketApp:
    users = {}

    def __init__(self, model,upload_folder, config, spec, database_uri):
        
        self.model = model
        
        self.app = Flask(__name__)
        self.app.secret_key = 'BAD_SECRET_KEY'
        self.app.config['SESSION_TYPE'] = 'sqlalchemy'
        self.app.config['SQLALCHEMY_DATABASE_URI'] = database_uri
        self._db_session = scoped_session(
            sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=DataController.engine
            )
        )

        self._roles = {}

        self._db_session.query(Session).delete()  # clear out any old sessions from last run
        if self._db_session.query(Role).count() == 0:
            self._populate_roles()

        for role in self._db_session.query(Role).all():
            self._roles[role.name] = role

        self.socketio = SocketIO(self.app)
        self.upload_folder = upload_folder
        self.config_path = "";

        self._control_queue = []
        self._last_interaction = None
        
        # get configuration
        self.loggerConfig = LoggerConfig(config)

        self.loggerSpecification = LoggerSpecification(spec)
        
        # parameters
        self.sensor = "Roman"
        self.data_loaded = False
        self.usb_drive = ""
        self.weld_mode = 0 # 0: normal #1: orbital 
        self.spectrometer_settings = 1  # 1: = HR1055
        
        # status
        self.live_measurement_running = False 

        # handle routing
        self._register_routing()

        # handle session management
        self._register_session_events()
        
        # register socket events - live view
        self.register_socket_events_live_view()
        
        # register sockets events - replay mode
        self.register_socket_events_replay_mode()
        
        # register socket events - file transfer
        self.register_socket_events_file_transfer()
        
        # register socket events - specifications
        self.register_socket_events_specifications()
        
        # register socket events - settings
        self.register_socket_events_settings()
        
        # register socket events - home
        self.register_socket_events_home()
        
        # register socket events - overview
        self.register_socket_events_overview()

        self._check_alive_sessions()
        
        # create object live Thread
        # self.liveThread = LiveThread(self.socketio)
        self.replayMode = ReplayThread(self.model,self.socketio, self.loggerConfig)
        self.replayThread = None
        
        
        self.liveMode = LiveThread(self.model,self.socketio,self.loggerConfig)
        self.liveThread = None
        
        self.overviewMode = OverviewMode(self.model,self.socketio,self.loggerConfig)
        

        
        
       

    def run(self):
        self.replayThread = self.socketio.start_background_task(self.replayMode.run)
        self.liveThread = self.socketio.start_background_task(self.liveMode.run)

        self.socketio.run(self.app, host='0.0.0.0', port=5000)

        
    def stop(self):
        print("Stopping server...")
        # if self.replayThread.isAlive():
        self.replayMode.stopThread()
        self.replayThread.join()
        
        # if self.liveThread.is_alive():
        #     self.liveMode.stopThread()
        #     self.liveThread.join()
        self.socketio.stop()

    def _populate_roles(self):
        roles = [
            Role('Viewer'),
            Role('Controller', control=True)
        ]

        self._db_session.add_all(roles)
        self._db_session.commit()
        
    def _register_routing(self):
        
        @self.app.route('/')
        def index():
            return render_template('index.html', is_controller = session.get('is_controller'))

        @self.app.route('/plot')
        def plot():
            return render_template('plot.html', is_controller = session.get('is_controller'))

        @self.app.route('/overview')
        def overview():
            return render_template('overview.html', is_controller = session.get('is_controller'))
        
        @self.app.route('/specifications')
        def specifications():
            return render_template('specifications.html', is_controller = session.get('is_controller'))

        @self.app.route('/settings')
        def settings():
            return render_template('settings.html', is_controller = session.get('is_controller'))

        @self.app.route('/replay')
        def replay():
            return render_template('replay.html', is_controller = session.get('is_controller'))

        @self.app.route('/file_transfer')
        def file_transfer():
            return render_template('file_transfer.html', is_controller = session.get('is_controller'))
        
        @self.app.route('/maintenance')
        def maintenance():
            return render_template('maintenance.html', is_controller = session.get('is_controller'))
        
    def _register_session_events(self):
        @self.socketio.on('connect', namespace='/')
        def handle_connect():
            is_controller = False
            query_dict = {}

            params = request.query_string.decode().split('&')
            for param in params:
                key, value = param.split('=')
                query_dict[key] = value

            sid = query_dict.get('session_id')
            print("Connect session: ", sid)
            if sid != '':
                # handle reconnect
                session = self._db_session.query(Session).filter(Session.session_id == sid).first()
                if session.active:
                    # connection already active
                    print(f"Error connection to session {sid} already exists")
                else:
                    #reconnect
                    session.connection_id = request.sid
                    session.active = True
                    self._db_session.commit()

                    session = self._db_session.query(Session).filter(Session.session_id == sid).first()
                    if session is not None:
                        print(session.role)
                        is_controller = session.role.control

            else:
                sid = request.sid

                # add session to db
                session = Session()
                session.session_id = request.sid
                session.start_time = datetime.datetime.now()
                session.role = self._db_session.merge(self._roles['Viewer'])
                session.active = True
                session.connection_id = request.sid

                self._db_session.add(session)
                self._db_session.commit()

                emit('save_sid', {'sid': request.sid}, to=request.sid)  # save sid as cookie in client browser

            print(is_controller)
            if is_controller:
                emit('set_controller', to=session.connection_id)  # notify user of active control state

        @self.socketio.on('disconnect', namespace='/')
        def handle_disconnect():
            session = self._db_session.query(Session).filter(Session.connection_id == request.sid).first()
            if session is not None:  # session already exists
                session.active=False
                self._db_session.commit()

                all_sessions = self._db_session.query(Session).filter(Session.active).order_by(Session.start_time.asc()).all()
                if len(all_sessions) > 0:
                    emit('set_controller', to=all_sessions[0].session_id)  # notify next user of gained controller state
            else:
                print("Unknown session disconnected: ", request.sid)

        @self.socketio.on('request_control', namespace='/')
        def request_control(data):
            session = self._db_session.query(Session).filter(Session.session_id == data['sid']).first()
            controller_session = self._db_session.query(Session).join(Session.role).filter(Session.active).filter(Role.control).first()
            if controller_session is None:
                print("Set controller")
                session.role = self._db_session.merge(self._roles['Controller'])
                self._db_session.commit()
                emit('set_controller', to=session.connection_id)  # notify next user of gained controller state

    def _check_alive_sessions(self):
        sessions = self._db_session.query(Session).all()
        for session in sessions:
            active = session.active
            if session.active:
                try:
                    active = self.socketio.call('check_alive', to=session.connection_id, timeout=5)

                except TimeoutError as e:
                    active = False

            if not active:
                self._db_session.delete(session)

        self._db_session.commit()

    
            
     # Home Page
    def register_socket_events_home(self):
        
         # Load Home Page
        @self.app.route('/load_home_page', methods=['POST'])
        def button_start_home_page_click():
            
            # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
            
            # stop live measurement if it is running
            if self.liveMode.isMeasurementRunning():
                self.stop_live_measurement()
                
            print("Home Page Loaded!")
            return jsonify({'message': 'Home Page Loaded!'})
        
    # Specifications
    def register_socket_events_specifications(self):

        # Load Specifications Page
        @self.app.route('/load_specifications_page', methods=['POST'])
        def button_start_specifications_page_click():
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
            
            if self.liveMode.isMeasurementRunning():
                self.stop_live_measurement()
            
            print("Specifications Page Loaded!")
            return jsonify({'message': self.weld_mode})
        
        # Get the list of available files
        @self.app.route('/get_parameter_info', methods=['GET'])
        def get_parameter_data_specifications():

            print("get parameter info specifications")
            
            fs = []
            
            
            # for ch in self.loggerConfig.parameters:
                # fs.append(ch.fs/ch.resample_factor); 
                # print(ch.__dict__)   
                

            
            return jsonify({"parameters":[ch.__dict__ for ch in self.loggerSpecification.parameters]})
        
    
        # Load Settings Page
        @self.app.route('/set_spec', methods=['POST'])
        def set_spec():
            
            new_spec = request.form.get('spec', '')
            specName = request.form.get('specName', '')
            
            print("new spec", new_spec)
            print("spec name", specName)   
            
             # generate save path according to specName and timestamp
            save_path = os.path.join(self.upload_folder, specName + "_" + time.strftime("%Y%m%d-%H%M%S") + "_spec.toml")
            
            with open(save_path, 'w') as file:
                file.write(new_spec) 
                
            # time.sleep(5)
            with open(save_path, 'r') as f:
                spec = toml.load(f)
                
            # update logger Spec
            self.loggerSpecification.reset()
            self.loggerSpecification.setSpecification(spec)
            
            # update model
            self.model.setSpec(spec)
            
            self.spec_path = save_path
            
            return jsonify({'message': "spec set"})
        
        # Load Settings Page
        @self.app.route('/load_spec', methods=['POST'])
        def load_spec():
            
            specFileName = request.form.get('specFileName', '')
            print("spec name", specFileName)
            
            self.spec_path = os.path.join(self.upload_folder, specFileName)
            
            with open(self.spec_path, 'r') as f:
                spec = toml.load(f)
                
            # update logger Spec
            self.loggerSpecification.reset()
            self.loggerSpecification.setSpecification(spec)
            
            # update model
            self.model.setSpec(spec)
            
            
            return jsonify({'message': "config set"})
        
           
        # Get the list of available files
        @self.app.route('/get_toml_spec_files', methods=['GET'])
        def get_toml_spec_files():
            print("Get Files!")
            # Provide the list of available files as a JSON response
            print(self.get_available_toml_spec_files())
            return jsonify({'available_files': self.get_available_toml_spec_files()})
            
    # Settings
    def register_socket_events_settings(self):
        
         # Load Settings Page
        @self.app.route('/load_settings_page', methods=['POST'])
        def button_start_settings_page_click():
            
            # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
            
            # stop live measurement if it is running
            if self.liveMode.isMeasurementRunning():
                self.stop_live_measurement()
                
            print("Settings Page Loaded!")
            return jsonify({'message': self.weld_mode})
        
        # Get Weld Mode
        @self.app.route('/get_weld_mode', methods=['POST'])
        def get_weld_mode():
            print("get weld mode")
           
            return jsonify({'message': self.weld_mode})
        
        # Get Plot Settings
        @self.app.route('/get_plot_settings', methods=['GET'])
        def get_plot_settings():
            print("get plot settings")
            
            # read plot settings toml file
            with open("config/plot_config.toml", 'r') as f:
                plot_settings = toml.load(f)
                
            return jsonify({'message': plot_settings})
        
        
        
        # Load Settings Page
        @self.app.route('/set_config', methods=['POST'])
        def set_config():
            
            new_config =request.form.get('config', '')
            configName = request.form.get('configName', '')
            
            print("new config", new_config)
            print("config name", configName)   
            
             # generate save path according to configName and timestamp
            save_path = os.path.join(self.upload_folder, configName + "_" + time.strftime("%Y%m%d-%H%M%S") + "_config.toml")
            
            with open(save_path, 'w') as file:
                file.write(new_config) 
                
            # time.sleep(5)
            with open(save_path, 'r') as f:
                config = toml.load(f)
                
            # update logger Config
            self.loggerConfig.reset()
            self.loggerConfig.setConfig(config)
            
            # # update loggerconfig in live mode
            # self.liveMode.setLoggerConfig(self.loggerConfig)
          
            # # update logger config in replay mode
            # self.replayMode.setLoggerConfig(self.loggerConfig)
            
            # # update logger config in overview mode
            # self.overviewMode.setLoggerConfig(self.loggerConfig)
            
            # update model
            self.model.setConfig(config);
            
            self.config_path = save_path;
           
            
            # save the configuration to disk
            # with open(save_path, 'w') as f:
            #     toml.dump(new_config, f)
            
            return jsonify({'message': "config set"})
        
         # Load Settings Page
        @self.app.route('/set_config_axes', methods=['POST'])
        def set_config_axes():
            print("set config axes")
            new_config =request.form.get('config', '')
            
             # generate save path according to configName and timestamp
            save_path = os.path.join("config/plot_config.toml")
            
            with open(save_path, 'w') as file:
                file.write(new_config) 
                
            
            return jsonify({'message': "config axes set"})
        
        # Load Settings Page
        @self.app.route('/load_config', methods=['POST'])
        def load_config():
            
            configFileName = request.form.get('configFileName', '')
            print("config name", configFileName)
            
            self.config_path = os.path.join(self.upload_folder, configFileName)
            
            with open(self.config_path, 'r') as f:
                config = toml.load(f)
                
            # update logger Config
            self.loggerConfig.reset()
            self.loggerConfig.setConfig(config)
            
            # # update loggerconfig in live mode
            # self.liveMode.setLoggerConfig(self.loggerConfig)
            
            # # update loggerconfig in replay mode
            # self.replayMode.setLoggerConfig(self.loggerConfig)
            
            # # update loggerconfig in overview mode
            # self.overviewMode.setLoggerConfig(self.loggerConfig)
            
            # update model
            self.model.setConfig(config);
            
            
            return jsonify({'message': "config set"})
        
    
           # Load Settings Page
        @self.app.route('/weld_mode_select', methods=['POST'])
        def button_weld_mode_select():
            textfield_value = request.form.get('textfield', '')
            
            print("textfield_value", textfield_value)
            
            if textfield_value=="normal":
                self.weld_mode = 0;
            elif textfield_value=="orbital":
                self.weld_mode = 1;
                
            # load default configuration for the weld mode
            if self.weld_mode==0:
                with open("config/config.toml", 'r') as f:
                    config = toml.load(f)
            elif self.weld_mode==1:
                with open("config/config_orbital.toml", 'r') as f:
                    config = toml.load(f)
                print("orbital mode")
                
            # get configuration
            self.loggerConfig.reset()
            self.loggerConfig.setConfig(config)
            
            # # update loggerconfig in live mode
            # self.liveMode.setLoggerConfig(self.loggerConfig)
            
            # update config in model
            self.model.setConfig(config)
            
            # update weld mode in model
            self.model.setMode(self.weld_mode)
           
            print("Weld Mode Select!")
            return jsonify({'message': 'Weld Mode Selected!'})
        
        @self.app.route('/spectrometer_settings_select', methods=['POST'])
        def spectrometer_settings_select():
            textfield_value = request.form.get('textfield', '')
            
            print("textfield_value", textfield_value)
            
            self.spectrometer_settings = int(textfield_value)
            command_str = f"SET|SPECTROMETER,RECIPE,{self.spectrometer_settings}|\n"
            print("Command: ", command_str)

            # Open UDP Socket and send start message
            UDP_IP = "127.0.0.1"
            UDP_PORT = 8585
            message_buffer = command_str.encode(encoding="ascii")
            sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
            
            # close socket
            sock.close()  
           
            print("Spectrometer Setting Select!")
            return jsonify({'message': 'Spectrometer Setting Selected!'})

        @self.app.route('/get_spectrometer_settings', methods=['GET'])
        def get_spectrometer_settings():
            settings_index = 0
            command_str = "GET|SPECTROMETER,RECIPE\n"

            UDP_IP = "127.0.0.1"
            UDP_PORT = 8585
            message_buffer = command_str.encode(encoding="ascii")
            sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            try:
                sock.sendto(message_buffer,(UDP_IP,UDP_PORT))

                response = sock.recv(1024)

                response = response.decode('ascii')
                if len(response) > 0:
                    settings_index = int(response.split(',')[-1])
                else:
                    settings_index = 0
            except Exception as e:
                print(f"Error when getting Spectrometer settings: {e}")
            return jsonify({'message': settings_index})
        
        
        @self.app.route('/scan_devices', methods=['GET'])
        def scan_devices():
            command_str = "SCAN\n"

            UDP_IP = "127.0.0.1"
            UDP_PORT = 8585
            message_buffer = command_str.encode(encoding="ascii")
            sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            try:
                sock.sendto(message_buffer,(UDP_IP,UDP_PORT))

                response = sock.recv(1024)
            except Exception as e:
                print(f"Error when scanning devices: {e}")
            return jsonify({'message': 0})
           
        # Get the list of available files
        @self.app.route('/get_toml_files', methods=['GET'])
        def get_toml_files():
            print("Get Files!")
            # Provide the list of available files as a JSON response
            return jsonify({'available_files': self.get_available_toml_files()})
        
         
        
        # Get the list of available files
        @self.app.route('/get_channel_info_settings', methods=['GET'])
        def get_channel_data_settings():

            print("get channel info settings")
            
            fs = []
            
            
            # for ch in self.loggerConfig.channels:
                # fs.append(ch.fs/ch.resample_factor); 
                # print(ch.__dict__)   
                

            
            return jsonify({"channels":[ch.__dict__ for ch in self.loggerConfig.channels],"weld_mode":self.weld_mode})
        
    # LIVE MODE
    def register_socket_events_live_view(self):
        
        # Get the list of available files
        @self.app.route('/get_channel_info', methods=['GET'])
        def get_channel_data():

            print("get channel info")
            
            fs = []
            
            
            # for ch in self.loggerConfig.channels:
                # fs.append(ch.fs/ch.resample_factor); 
                # print(ch.__dict__)   
                
 
            
            return jsonify({"channels":[ch.__dict__ for ch in self.loggerConfig.channels],"weld_mode":self.weld_mode})
        
        # Live Page Loaded
        @self.app.route('/load_live_page', methods=['POST'])
        def button_start_live_page_click():
            
            # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
            
            # if self.weld_mode==0:
            #     with open("config.toml", 'r') as f:
            #         config = toml.load(f)
            # elif self.weld_mode==1:
            #     with open("config_orbital.toml", 'r') as f:
            #         config = toml.load(f)
            #     print("orbital mode")
                
            # # get configuration
            # self.loggerConfig.reset()
            # self.loggerConfig.setConfig(config)
            
            # # print(self.loggerConfig.channels)
            # self.liveMode.setLoggerConfig(self.loggerConfig)
                
                
            print("LIve Page Loaded!")
            return jsonify({'message': 'Replay Page Loaded!'})

        @self.socketio.on('/btn_start_click', namespace="/")
        def button_start_click(data):
            print('Button Start Measurement Clicked!')
            session = self._db_session.query(Session).filter(Session.connection_id == request.sid).first()
            if session is not None and session.role.control:
                # Notify C-Program to start measurement
                # get File Name
                textfield_value = data['measurement_name']
                print("Measurement Name", textfield_value)
                
                # limit the textfield_value to 20 characters
                textfield_value = textfield_value[:20]
                pattern = r'[\\/:*?"<>|]'
                filename = re.sub(pattern, '_', textfield_value)
                
                print("filename", filename)
                
                # Open UDP Socket and send start message
                UDP_IP = "127.0.0.1"
                UDP_PORT = 8585
                message_buffer = bytearray(b'\x00'*32)
                message_buffer[:6]=b'START|'
                message_buffer[6:]=filename.encode()
                sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
                sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
                
                # close socket
                sock.close()  
                
                # start live thread measurement
                self.liveMode.reset()
                self.liveMode.startMeasurement()
                
                self.live_measurement_running = True
                
                    
                return {'message': 'Button Start Clicked!'}
        
            return {'message': 'Cannot start welding without control privilege!'}
        
        @self.socketio.on('/btn_stop_click', namespace="/")
        def button_stop_click():
            print('Button Stop Measurement Clicked!')
            session = self._db_session.query(Session).filter(Session.connection_id == request.sid).first()
            if session is not None and session.role.control:
            
                if (self.live_measurement_running):
                    self.stop_live_measurement()
                
                return {'message': 'Button Stop Clicked!'}
            return {'message': 'Cannot stop welding without control privilege!'}
        
        @self.socketio.on('/btn_clear_click', namespace="/")
        def button_clear_click():

            # This function will be called when the button is clicked
            print('Button Clear Clicked on the server side!')
            
            session = self._db_session.query(Session).filter(Session.connection_id == request.sid).first()
            if session is not None and session.role.control:
            
                if (self.live_measurement_running):
                    self.stop_live_measurement()
                
                # You can perform other actions here
                return jsonify({'message': 'Button Clear Clicked!'})
            
            return {'message': 'Cannot clear data without control privilege!'}
        
        @self.app.route('/get_weld_mode_live', methods=['GET'])
        def get_weld_mode_live():

    
            return jsonify({"weld_mode":self.weld_mode})
        
         
    
    # REPLAY MODE
    def register_socket_events_replay_mode(self):
        
        # Replay Replay Page
        @self.app.route('/load_replay_page', methods=['POST'])
        def button_start_replay_page_click():
            
            # create object Replay Thread
            if self.replayThread == None:
                 # create object Replay Thread
                self.replayThread = self.socketio.start_background_task(self.replayMode.run)
                
                
            # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
                
            print("Replay Page Loaded!")
            return jsonify({'message': 'Replay Page Loaded!'})
        
        # Replay Replay Page
        @self.app.route('/leave_replay_page', methods=['POST'])
        def button_stop_replay_page_click():
           
             # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
                print("clear replay on page leave")
            
           
            print("Replay Page Left!")
            return jsonify({'message': 'Replay Page Left!'})

        # Replay Start/Pause Button
        @self.app.route('/btn_replay_start_click', methods=['POST'])
        def button_replay_start_click():
            
            
            if (self.replayMode.isReplayRunning()):
                self.replayMode.stopReplay()
                print("Button Replay Pause Clicked!")
                return jsonify({'message': 'Button Replay Pause Clicked!'})
            if (not self.replayMode.isReplayRunning()):
                if self.data_loaded:
                    self.replayMode.startReplay()
                    print("Button Replay Start/Pause Clicked!")
                else:
                    print("No data loaded")
                return jsonify({'message': 'Button Replay Start Clicked!'})
            
        # Replay Clear Button
        @self.app.route('/btn_replay_clear_click', methods=['POST'])
        def button_replay_clear_click():
            print('Button Replay Clear Clicked!')
            
            self.replayMode.clearReplay()
            # self.data_loaded = False
            return jsonify({'message': 'Button Replay Clear Clicked!'})
        
        # Get the list of available files
        @self.app.route('/get_files', methods=['GET'])
        def get_files():
            print("Get Files!")
            # Provide the list of available files as a JSON response
            return jsonify({'available_files': self.get_available_files()})
        
        # load file
        @self.app.route('/load_file', methods=['POST'])
        def load_file():
            print("Load File!")
           
           # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay() # clearReplay stops and resets the replay
                self.replayMode.resetData()
                self.data_loaded = False
              
            # get the file name
            textfield_value = request.form.get('textfield')
            
            page_name_value = request.form.get('origin')
            print("page name", page_name_value)
            
            # get file path
            file_path = os.path.join(self.upload_folder, textfield_value);
            
            # distinguish file type according to date created
            target_date = '2024-02-28'
            
            # check date of file
            if (file_created_before(file_path, target_date)):
                print("File created before ", target_date)
                legal_data = self.replayMode.load_data_old(file_path)
                self.sensor='HKS'
            else:
                print("File created after ", target_date)
                if (page_name_value == 'replay'):
                    legal_data, self.loggerConfig = self.replayMode.load_data(file_path)
                else:
                    
                    # 
                    legal_data, self.loggerConfig = self.overviewMode.load_data(file_path)
                    
                    # # send data to client
                    self.overviewMode.sendData()
                    
                    # run algo
                    self.overviewMode.runAlgo()
                    
                
            # notify legality of data
            if legal_data:
                status = "Data is legal"
                print("Data is legal")
            else:
                status = "Data is not legal"
                print("Data is not legal")
                
            self.data_loaded = True
            
            # send status and also channel info
            self.socketio.emit('update_status', {'data': legal_data}, namespace='/test')
            # send channel info
            self.socketio.emit('update_channel_info', {'channels':[ch.__dict__ for ch in self.loggerConfig.channels]}, namespace='/test')
            
            return jsonify({'message': f'Textfield Value: {textfield_value}'})  
        
        # Speed selected
        @self.app.route('/speed_select', methods=['POST'])
        def speed_selected():
     
            
            print('Speed Select:')
    
            textfield_value = request.form.get('textfield', '')
            replay_speed = float(textfield_value)
            print("selected speed", replay_speed)
            self.replayMode.setReplaySpeed(replay_speed)
            return jsonify({'message': f'Textfield Value: {textfield_value}'})  
        
          # Get the list of available files
        @self.app.route('/get_channel_info_replay', methods=['GET'])
        def get_channel_data_replay():

            print("get channel info replay at start")
            
            fs = []
            
            # if self.weld_mode==0:
            #     with open("config.toml", 'r') as f:
            #         config = toml.load(f)
            # elif self.weld_mode==1:
            #     with open("config_orbital.toml", 'r') as f:
            #         config = toml.load(f)
            #     print("orbital mode")
                
            # # get configuration
            # self.loggerConfig.reset()
            # self.loggerConfig.setConfig(config)
            
            # # print(self.loggerConfig.channels)
            # self.liveMode.setLoggerConfig(self.loggerConfig)
            
            # for ch in self.loggerConfig.channels:
               
            #     print(ch.__dict__)
            return jsonify({"channels":[ch.__dict__ for ch in self.loggerConfig.channels], "weld_mode":self.weld_mode})
        
        @self.app.route('/get_weld_mode_replay', methods=['GET'])
        def get_weld_mode_replay():

    
            return jsonify({"weld_mode":self.weld_mode})
                
                
     # File Transfer
    def register_socket_events_file_transfer(self):
        
         # Load Settings Page
        @self.app.route('/load_file_page', methods=['POST'])
        def button_start_file_page_click():
            
            # stop replay if it is running
            if self.replayMode.isReplayRunning():
                self.replayMode.clearReplay()
                self.replayMode.resetData()
                self.data_loaded = False
            
            # stop live measurement if it is running
            if self.liveMode.isMeasurementRunning():
                self.stop_live_measurement()
                
            print("File Page Loaded!")
            return jsonify({'message': 'File Page Loaded!'})
        
         # Get the list of available files
        @self.app.route('/get_drives', methods=['GET'])
        def get_usb_drives():
  
            print("Get Drives!")
            # Provide the list of available files as a JcSON response
            list_of_drives = self.list_usb_drives()
            print(len(list_of_drives))
            
                
            return jsonify({'available_drives': self.list_usb_drives()})
        
        # Get the list of available files
        @self.app.route('/get_files_file_transfer', methods=['GET'])
        def get_files_file_transfer():
            print("Get Files for file transfer!")
            # Provide the list of available files as a JSON response
            return jsonify({'available_files': self.get_available_toml_and_bin_files()})
        
        @self.app.route('/copy_files', methods=['POST'])
        def handle_selected_values():
            data = request.get_json()
            sid = data.get('sid', None)
            selected_values = data.get('selectedValues', [])
            copied_files = []
            
            if self.usb_drive == "":
                print("No USB Drive selected")
                return jsonify({'error': 'No USB Drive selected!'})
            else:
                # copy selected files to USB drive
                copy_success = 0
                copy_error = 0
                failed_files = []
                for file in selected_values:

                    if (self.copy_file_safely(os.path.join(self.upload_folder, file), self.usb_drive)):
                        copied_files.append(file)
                        copy_success += 1
                    else:
                        failed_files.append(file)
                        copy_error += 1

                    msg = {'success': float(copy_success) / len(selected_values),
                           'error': float(copy_error) / len(selected_values),
                           'error_files': failed_files
                    }
                    if sid is not None:
                        self.socketio.emit(
                            '/file_transfer_progress',
                            {'data': msg},
                            to=sid,
                            namespace='/test'
                        )
                        eventlet.sleep(0)  # yield control to allow for update to be sent


            # Return a response if necessary
            print("files copied")
            
            return jsonify({'message': copied_files})
        
        @self.app.route('/remove_files', methods=['POST'])
        def remove_files():
            data = request.get_json()
            selected_values = data.get('selectedValues', [])
            removed_files = []
            
            for file in selected_values:
                if os.path.exists(os.path.join(self.upload_folder,file)):
                    os.remove(os.path.join(self.upload_folder,file))
                    removed_files.append(file)


            # Return a response if necessary
            print("removed files: ", removed_files)
            
            return jsonify({'message': removed_files})
        
         # File selected
        @self.app.route('/select_drive', methods=['POST'])
        def select_drive():
            print('Drive selected!')
            
            textfield_value = request.form.get('textfield', '')
            
            print("usb drive ", textfield_value)
            self.usb_drive= textfield_value
            
            # check if USB_Drive is valid
            if os.path.isdir(self.usb_drive):
                print("USB Drive is valid")
                
                # get list of all binary files in USB Drive
                usb_files = [f for f in os.listdir(self.usb_drive) if os.path.isfile(os.path.join(self.usb_drive, f)) and f.endswith('.bin')]
                print(usb_files)
                
            else:
                print("USB Drive is not valid")
            
            return jsonify({'message': usb_files})  
        
           # Overview Page
    def register_socket_events_overview(self):
        
         # Load Home Page
        @self.app.route('/load_overview_page', methods=['POST'])
        def button_start_overview_page_click():
            
            print("Overview Page Loaded!")

            return jsonify({'message': 'Overview Page Loaded!'})  
                      
    # Get the list of available files in upload folder that have file extension .bin
    def get_available_files(self):
        return sorted([f for f in os.listdir(self.upload_folder) if os.path.isfile(os.path.join(self.upload_folder, f)) and f.endswith('.bin')])
    
     # Get the list of available files in upload folder that have file extension .toml
    def get_available_toml_files(self):
        return sorted([f for f in os.listdir(self.upload_folder) if os.path.isfile(os.path.join(self.upload_folder, f)) and f.endswith('_config.toml')])

     # Get the list of available specification files in upload folder that have file extension .toml
    def get_available_toml_spec_files(self):
        return sorted([f for f in os.listdir(self.upload_folder) if os.path.isfile(os.path.join(self.upload_folder, f)) and f.endswith('_spec.toml')])
    
    def get_available_toml_and_bin_files(self):
        return sorted([f for f in os.listdir(self.upload_folder) if os.path.isfile(os.path.join(self.upload_folder, f)) and (f.endswith('.toml') or f.endswith('.bin')) ])
    
    
    #======================================================================
    # FILE TRANSFER
    #=====================================================================
    def list_usb_drives(self):
        usb_drives = []

        for partition in psutil.disk_partitions():
            if 'removable' in partition.opts or 'usb' in partition.opts:
                usb_drives.append(partition.device)
            if partition.mountpoint.startswith('/media'):
                usb_drives.append(partition.mountpoint)

        
        usb_drives.append("C:/Users/with/Documents/DigitalWolfram/Test Data/copy")

        return usb_drives
    
    


   

    def copy_file_safely(self,source_path, destination_path):
        # Check if the source file exists
        if not os.path.exists(source_path):
            print(f"Error: Source file '{source_path}' does not exist.")
            return

        # Check if the destination path is valid
        if not os.path.isdir(destination_path):
            print(f"Error: Destination path '{destination_path}' is not a valid directory.")
            return
        
        # check if file in destination path already exists
        if os.path.exists(os.path.join(destination_path, os.path.basename(source_path))):
            print(f"Error: File '{os.path.basename(source_path)}' already exists in '{destination_path}'.")
            return

        # Copy the file if both checks pass
        shutil.copy2(source_path, os.path.join(destination_path, os.path.basename(source_path)))
        print(f"File copied successfully from '{source_path}' to '{destination_path}'.")
        return True

    def stop_live_measurement(self):
        
        # Open UDP Socket and send stop message
        UDP_IP = "127.0.0.1"
        UDP_PORT = 8585
        message_buffer = bytearray(b'\x00'*32)
        message_buffer[:4]=b'STOP'
        sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
        sock.close()
        
        # stop live thread measurement
        self.liveMode.stopMeasurement()
        
        self.live_measurement_running = False

   
            
# if __name__ == '__main__':
#     # load configuration
#     with open("config.toml", 'r') as f:
#         config = toml.load(f)
        
#     upload_folder = r'E:\temp\example_data'
#     app = SocketApp(upload_folder, config)
    

#     # # Handle termination signal
#     # def signal_handler(sig, frame):
#     #     app.stop()
        
#     # signal.signal(signal.SIGINT, signal_handler)  
    
#     app.run()
    
