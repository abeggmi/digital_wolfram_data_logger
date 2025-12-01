import eventlet
import functools

import os
from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
from socketio import exceptions
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import scoped_session, sessionmaker
import socket
from .database.data_controller import DataController
from .database.session import Session
from .database.role import Role
from DW_Controller.live_mode import LiveThread
from DW_Controller.replay_mode import ReplayThread
from DW_Controller.overview_mode import OverviewMode
from DW_Controller.database.base import Base
from DW_Controller.jc_client import JCClient
from DW_Controller.connection_state_machine import StateMachine, ConnectionState, ConnectionEvent
import os
import time, datetime
from DW_Controller.load_data import file_created_before, is_legal_data
import psutil, shutil
import toml
from DW_Model.dw_session_controller import DWSessionController
from DW_Controller.logger_config import LoggerConfig
from DW_Controller.logger_specification import LoggerSpecification
import re

class Webserver:
    def __init__(self,upload_folder, channel_config, spec, tech, config):
        
        self._default_channel_config = channel_config
        self._default_spec_config = spec
        self._default_tech_config = tech
        self._default_config = config
        
        self._roles = {}
        
        self.app = Flask(__name__)
        self.app.secret_key = 'BAD_SECRET_KEY'
        self.app.config['SESSION_TYPE'] = 'sqlalchemy'
        self.app.config['SQLALCHEMY_DATABASE_URI'] = config['database_string']
        self._db_session = scoped_session(
            sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=DataController.engine
            )
        )

        self._db_session.query(Session).delete()  # clear out any old sessions from last run
        self._db_session.commit()
        if self._db_session.query(Role).count() == 0:
            self._populate_roles()

        for role in self._db_session.query(Role).all():
            self._roles[role.name] = role

        self.socketio = SocketIO(self.app)
        self.upload_folder = upload_folder
        self.config_path = "";
        
        # get configuration
        self.loggerConfig = LoggerConfig(channel_config)

        self.loggerSpecification = LoggerSpecification(spec)
        
        # parameters
        self.sensor = "Roman"
        self.data_loaded = False
        self.usb_drive = ""
        self.weld_mode = 0 # 0: normal #1: orbital 
        self.spectrometer_settings = 1
        self._voltage_channel = 0
        self._current_channel = 1
        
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

        # register socket events - maintenance
        self.register_socket_events_maintenance()

        self._check_alive_sessions()
        
        # create object live Thread
        # self.liveThread = LiveThread(self.socketio)
        self._replay_sessions = {}

        self._live_mode_controller = DWSessionController(self._default_channel_config, self._default_spec_config, self._default_tech_config)  # only one live mode active at a time. 
        #self.live_mode = LiveThread(self._live_mode_controller,self.socketio,self.loggerConfig)
        #self.liveThread = None
        self._hardware_socket = JCClient(self._live_mode_controller,self.socketio,self.loggerConfig)
        self._hardware_socket.set_socket_options()
        self._hardware_connection = StateMachine(self._hardware_socket, self)
        self._hardware_connection.current_state = ConnectionState.IDLE
        
        self.overviewMode = OverviewMode(self._live_mode_controller,self.socketio,self.loggerConfig)

    def run(self):
        #self.liveThread = self.socketio.start_background_task(self.live_mode.run)
        self._connection_state_thread = self.socketio.start_background_task(self._update_connection_state)
        self._hardware_connection.event_queue.put(ConnectionEvent.CONNECT)

        self.socketio.run(self.app, host='0.0.0.0', port=5000)

        
    def stop(self):
        print("Stopping server...")
        # if self.replayThread.isAlive():
        for session_id, replay_session in self._replay_sessions.items():
            replay_mode, replay_thread, replay_buffer_thread = replay_session
            replay_mode.stop_buffered_load()
            if replay_buffer_thread is not None:
                replay_buffer_thread.join()
            replay_mode.stopThread()
            replay_thread.join()
        
        #if self.liveThread.is_alive():
        #    self.live_mode.stopThread()
        #   self.liveThread.join()
            
        self.socketio.stop()
        self._hardware_socket.event_queue.put(ConnectionEvent.STOP)

    def _populate_roles(self):
        roles = [
            Role('Observer'),
            Role('Controller', control=True)
        ]

        self._db_session.add_all(roles)
        self._db_session.commit()

    def _get_session(self, connection_id):
        session = self._db_session.query(Session).filter(Session.connection_id == connection_id).first()
        return session
    
    def _update_connections(self):
        controller_session = self._db_session.query(Session).join(Session.role).filter(Role.control).first()
        if controller_session is not None:
            session_data = {}
            for session in self._db_session.query(Session).all():
                session_data[str(session.id)] = {
                    'page': session.page,
                    'started': (datetime.datetime.now() - session.start_time).total_seconds(),
                    'show': not session.role.control
                    }
            self.socketio.emit('update_connections', session_data, to=controller_session.connection_id)
        return

    def _update_connection_state(self):
        while True:
            try:
                if self._hardware_connection.event_queue.empty():
                    pass
                else:
                    event = self._hardware_connection.event_queue.get(timeout=1)
                    status, message = self._hardware_connection.dispatch(event)
                    print(message)
                    if status < 0:
                        self.socketio.emit('connection_state_update_error', {"message": message})
            
            except Exception as e:
                pass
            finally:
                self._hardware_connection.update()
                time.sleep(0.5)

    def update_device_info(self):
        self.spectrometer_settings = self._hardware_socket.recipeNr
        voltage_channel = self._voltage_channel
        current_channel = self._current_channel
            
        self.socketio.emit('update_device_info', {'params': {'recipe_nr': self.spectrometer_settings, 'voltage_channel_index': voltage_channel, 'current_channel_index': current_channel}})


    def control_auth(self, func):
        """
        Decorator to execute decorated fuction only if the requesting session is registered on the server with controller permissions
        """
        @functools.wraps(func)
        def decorated_function(*args, **kwargs):
            session = self._get_session(request.sid)
            if session is not None and session.role.control:
                return func(*args, **kwargs)
            else:
                return {'error': 'Insufficient permissions for the requested action'}
        return decorated_function
        
    def _register_routing(self):
        
        @self.app.route('/')
        def index():
            return render_template('index.html')
        
        @self.app.route('/error')
        def error():
            return render_template('error_page.html')
        
        @self.app.route('/disconnected')
        def disconnected():
            return render_template('disconnected.html')

        @self.app.route('/plot')
        def plot():
            return render_template('plot.html', control_mode="live")

        @self.app.route('/overview')
        def overview():
            return render_template('overview.html')
        
        @self.app.route('/specifications')
        def specifications():
            return render_template('specifications.html')

        @self.app.route('/settings')
        def settings():
            return render_template('settings.html')

        @self.app.route('/replay')
        def replay():
            return render_template('plot.html', control_mode="replay")

        @self.app.route('/file_transfer')
        def file_transfer():
            return render_template('file_transfer.html')
        
        @self.app.route('/maintenance')
        def maintenance():
            return render_template('maintenance.html')
        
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
            session = None
            if sid != '':
                # handle reconnect
                session = self._db_session.query(Session).filter(Session.session_id == sid).first()

            if session is not None:
                #reconnect
                session.connection_id = request.sid
                self._db_session.commit()

                session = self._db_session.query(Session).filter(Session.session_id == sid).first()
                if session is not None:
                    print(session.role)
                    is_controller = session.role.control

            else:  # new session or browser still active from previous session
                num_sessions = len(self._db_session.query(Session).all())
                if num_sessions >= self._default_config['server_connection_pool']:
                    self.socketio.emit('connection_refused', to=request.sid)
                else:
                    sid = request.sid

                    # add session to db
                    session = Session()
                    session.session_id = request.sid
                    session.start_time = datetime.datetime.now()
                    session.connection_id = request.sid

                    if num_sessions == 0:
                        session.role = self._db_session.merge(self._roles['Controller'])
                        is_controller = True
                    else:
                        session.role = self._db_session.merge(self._roles['Observer'])

                    try:
                        self._db_session.add(session)
                        self._db_session.commit()
                    except OperationalError:
                        self._db_session.rollback()
                        self._db_session.add(session)
                        self._db_session.commit()
                    finally:
                        emit('save_sid', {'sid': request.sid}, to=request.sid)  # save sid as cookie in client browser

            if is_controller:
                emit('set_controller', to=session.connection_id)  # notify user of active control state
            return {'message': 'Connection handling done!'}
        
        
        @self.socketio.on('disconnect', namespace='/')
        def handle_disconnect():
            session = self._get_session(request.sid)
            if session is not None and session.session_id in self._replay_sessions.keys():
                replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
                replay_mode.stop_buffered_load()
                if replay_buffer_thread is not None:
                    replay_buffer_thread.join()

                replay_mode.stopThread()
                replay_thread.join()

                del self._replay_sessions[session.session_id]

                self._update_connections()

        @self.socketio.on('request_control', namespace='/')
        def request_control(data):
            session = self._db_session.query(Session).filter(Session.session_id == data['sid']).first()
            print("Control requested by: ", session.session_id)
            controller_session = self._db_session.query(Session).join(Session.role).filter(Role.control).first()

            allow_control = False
            if controller_session is None:
                allow_control = True
            else:
                allow_control = not self._check_alive_session(controller_session)

            if allow_control:
                session.role = self._db_session.merge(self._roles['Controller'])
                self._db_session.commit()
                emit('set_controller', to=session.connection_id)  # notify next user of gained controller state
            
            return {'message': 'Control request handled!'}

        @self.socketio.on('relinquish_control', namespace='/')
        @self.control_auth
        def relinquish_control(data):
            session = self._db_session.query(Session).filter(Session.session_id == data['sid']).first()
            session.role = self._db_session.merge(self._roles['Observer'])
            self._db_session.commit()
            return {'message': 'Control release handled!'}

    def _check_alive_sessions(self):
        sessions = self._db_session.query(Session).all()
        for session in sessions:
            self._check_alive_session(session)

    def _check_alive_session(self, session):
        old_connection_id = session.connection_id
        try:
            active = self.socketio.call('check_alive', to=session.connection_id, timeout=self._default_config['technical_data']['check_alive_timeout_s'])
            print("Check session active:", active)

        except exceptions.TimeoutError as e:
            print("Old controller not responding, checking if controller changed")
            self._db_session.expire(session)  # without this line, sqlalchemy reuses the result from the query calling for the check, doesn't check if controller changed since request was made.
            controller_session = self._db_session.query(Session).join(Session.role).filter(Role.control).first()
            
            if old_connection_id == controller_session.connection_id:
                print("Controller inactive, taking control")
                active = False
            else:
                print("Controller changed during request, control denied.")
                active = True
        finally:

            if not active:
                self._db_session.delete(session)
                self._db_session.commit()

            return active
    
    def _handle_page_change(self, new_page=None):

        session = self._get_session(request.sid)
        # only change running actions if controller changes page.
        if session is not None:
            # stop replay for this client if it is running
            if session.session_id in self._replay_sessions.keys():
                replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
                if replay_mode.isReplayRunning():
                    replay_mode.clearReplay()
                    replay_mode.resetData()
                    self.data_loaded = False
            
            # stop live measurement if it is running
            #if self.live_mode.isMeasurementRunning():  # TODO: change to work with JCCLient
            #    self.stop_live_measurement()

            session.page = new_page
            self._db_session.commit()

        self._update_connections()
            
     # Home Page
    def register_socket_events_home(self):
        
         # Load Home Page
        @self.socketio.on('load_home_page', namespace='/')
        def load_home_page():
            self._handle_page_change(new_page='Home')
                
            print("Home Page Loaded!")
            return {'message': 'Home Page Loaded!'}
        
        @self.socketio.on('connect_hardware_socket', namespace='/')
        @self.control_auth
        def connect_hardware_socket():
            try:
                self._hardware_connection.event_queue.put(ConnectionEvent.CONNECT)
            except:
                return {'error': 'Error: Connection could not be established'}
            return {'message': 'Connection request sent'}
        
        @self.socketio.on('get_connection_status', namespace='/')
        def get_connection_status():
            return{'status': self._hardware_connection.current_state._name.value}
        
        @self.socketio.on('disconnect_hardware_socket', namespace='/')
        @self.control_auth
        def disconnect_hardware_socket():
            try:
                self._hardware_connection.event_queue.put(ConnectionEvent.DISCONNECT)
            except:
                return {'error': 'Error: Connection could not be terminated'}
            return {'message': 'Connection terminated'}
        
        @self.socketio.on('reset_hardware_socket', namespace='/')
        @self.control_auth
        def reset_hardware_socket():
            try:
                self._hardware_connection.event_queue.put(ConnectionEvent.RESET)
            except:
                return {'error': 'Error: Connection could not be terminated'}
            return {'message': 'Connection reset'}
        
        @self.socketio.on('get_connection_status', namespace='/')
        def get_connection_status():
            return{'status': self._hardware_connection.current_state._name.value}
            
        
        @self.socketio.on('remove_connection', namespace='/')
        @self.control_auth
        def remove_connection(remove_id):
            remove_session = self._db_session.query(Session).filter(Session.id == remove_id).first()
            if remove_session is not None:
                replay_data = self._replay_sessions.get(remove_session.session_id)
                if replay_data is not None:
                    replay_mode, replay_thread, replay_buffer_thread = replay_data

                    replay_mode.stop_buffered_load()
                    if replay_buffer_thread is not None:
                        replay_buffer_thread.join()

                    replay_mode.stopThread()
                    replay_thread.join()

                    del self._replay_sessions[remove_session.session_id]

                self.socketio.emit('close_connection', to=remove_session.connection_id)

                self._db_session.delete(remove_session)
                self._db_session.commit()
                self._update_connections()
        
    def register_socket_events_maintenance(self):

         # Load Maintenance Page
        @self.socketio.on('load_maintenance_page', namespace='/')
        def load_maintenance_page():
            self._handle_page_change(new_page='Maintenance')
                
            print("Mainetenance Page Loaded!")
            return {'message': 'Mainetenance Page Loaded!'}
        
    # Specifications
    def register_socket_events_specifications(self):

        # Load Specifications Page
        @self.socketio.on('load_specifications_page', namespace='/')
        def button_start_specifications_page_click():
            self._handle_page_change(new_page='Specification')
            
            print("Specifications Page Loaded!")
            return {'message': self.weld_mode}
        
        # Get the list of available files
        @self.socketio.on('get_parameter_info', namespace='/')
        def get_parameter_data_specifications():
            print("get parameter info specifications")
            
            return {"parameters":[ch.__dict__ for ch in self.loggerSpecification.parameters]}
        
    
        # Load Settings Page
        @self.socketio.on('set_spec', namespace='/')
        @self.control_auth
        def set_spec(data):
            new_spec = data.get('spec', '')
            specName = data.get('specName', '')
            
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
            self._default_spec_config = spec
            session = self._get_session(request.sid)
            replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
            replay_mode.model.setSpec(spec)
            
            self.spec_path = save_path
            
            return {'message': "spec set"}
        
        # Load Settings Page
        @self.socketio.on('load_spec', namespace='/')
        @self.control_auth
        def load_spec(spec_file_name):
            
            print("spec name", spec_file_name)
            
            self.spec_path = os.path.join(self.upload_folder, spec_file_name)
            
            with open(self.spec_path, 'r') as f:
                spec = toml.load(f)
                
            # update logger Spec
            self.loggerSpecification.reset()
            self.loggerSpecification.setSpecification(spec)
            
            # update model
            self._default_spec_config = spec
            
            
            return {'message': "config set"}
        
           
        # Get the list of available files
        @self.socketio.on('get_toml_spec_files', namespace='/')
        def get_toml_spec_files():
            print("Get Files!")
            # Provide the list of available files as a JSON response
            print(self.get_available_toml_spec_files())
            return {'available_files': self.get_available_toml_spec_files()}
            
    # Settings
    def register_socket_events_settings(self):
        
         # Load Settings Page
        @self.socketio.on('load_settings_page', namespace='/')
        def button_start_settings_page_click():
            self._handle_page_change(new_page='Settings')

            print("Settings Page Loaded!")
            self.update_device_info()
            return {'message': {'weld_mode': self.weld_mode, 'spectrometer_recipes': self._default_tech_config['spectrometer_setting']}}
        
        # Get Plot Settings
        @self.socketio.on('get_plot_settings', namespace='/')
        def get_plot_settings():
            print("get plot settings")
            
            # read plot settings toml file
            with open("config/plot_config.toml", 'r') as f:
                plot_settings = toml.load(f)
                
            return {'message': plot_settings}
        
        
        # Load Settings Page
        @self.socketio.on('set_config', namespace='/')
        @self.control_auth
        def set_config(new_config, config_name):
            
            print("new config", new_config)
            print("config name", config_name)   
            
             # generate save path according to config_name and timestamp
            save_path = os.path.join(self.upload_folder, config_name + "_" + time.strftime("%Y%m%d-%H%M%S") + "_config.toml")
            
            with open(save_path, 'w') as file:
                file.write(new_config) 
                
            # time.sleep(5)
            with open(save_path, 'r') as f:
                config = toml.load(f)
                
            # update logger Config
            self.loggerConfig.reset()
            self.loggerConfig.setConfig(config)
            
            # # update loggerconfig in live mode
            # self.live_mode.setLoggerConfig(self.loggerConfig)
          
            # # update logger config in replay mode
            # self.replayMode.setLoggerConfig(self.loggerConfig)
            
            # # update logger config in overview mode
            # self.overviewMode.setLoggerConfig(self.loggerConfig)
            
            # update model
            self._default_channel_config = config
            
            self.config_path = save_path;
           
            
            # save the configuration to disk
            # with open(save_path, 'w') as f:
            #     toml.dump(new_config, f)
            
            return {'message': "config set"}
        
         # Load Settings Page
        @self.socketio.on('set_config_axes', namespace='/')
        @self.control_auth
        def set_config_axes(new_config):
            print("set config axes")
            
             # generate save path according to configName and timestamp
            save_path = os.path.join("config/plot_config.toml")
            
            with open(save_path, 'w') as file:
                file.write(new_config) 
                
            
            return {'message': "config axes set"}
        
        # Load Settings Page
        @self.socketio.on('load_config', namespace='/')
        @self.control_auth
        def load_config(message):
            configFileName = message['configFileName']
            
            print("config name", configFileName)
            
            self.config_path = os.path.join(self.upload_folder, configFileName)
            
            with open(self.config_path, 'r') as f:
                config = toml.load(f)
                
            # update logger Config
            self.loggerConfig.reset()
            self.loggerConfig.setConfig(config)
            
            # # update loggerconfig in live mode
            # self.live_mode.setLoggerConfig(self.loggerConfig)
            
            # # update loggerconfig in replay mode
            # self.replayMode.setLoggerConfig(self.loggerConfig)
            
            # # update loggerconfig in overview mode
            # self.overviewMode.setLoggerConfig(self.loggerConfig)
            
            # update model
            self._default_channel_config = config
            
            
            return {'message': "config set"}
        
    
           # Load Settings Page
        @self.socketio.on('weld_mode_select', namespace='/')
        @self.control_auth
        def button_weld_mode_select(weld_mode_name):
            
            print("textfield_value", weld_mode_name)
            
            if weld_mode_name=="normal":
                self.weld_mode = 0;
            elif weld_mode_name=="orbital":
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
            # self.live_mode.setLoggerConfig(self.loggerConfig)
            
            self._default_channel_config = config
           
            print("Weld Mode Select!")
            return {'message': 'Weld Mode Selected!'}
        
        @self.socketio.on('spectrometer_settings_select', namespace='/')
        @self.control_auth
        def spectrometer_settings_select(spectrometer_setting):
            print("textfield_value", spectrometer_setting)
            
            self.spectrometer_settings = int(spectrometer_setting)
            self._hardware_connection.event_queue.put(ConnectionEvent.CONFIGURE)
           
            print("Spectrometer Setting Select!")
            return {'message': 'Spectrometer Setting Selected!'}
        
        @self.socketio.on('vc_settings_change')
        @self.control_auth
        def vc_settings_change(message):
            voltage_channel_index = message.get('voltage_channel_index', None)
            if voltage_channel_index is not None:
                self._voltage_channel = voltage_channel_index
                
            current_channel_index = message.get('current_channel_index', None)
            if voltage_channel_index is not None:
                self._current_channel = current_channel_index
        
        @self.socketio.on('scan_devices', namespace='/')
        def scan_devices():
            pass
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
            return {'message': 0}
           
        # Get the list of available files
        @self.socketio.on('get_toml_files', namespace='/')
        def get_toml_files():
            print("Get Files!")
            # Provide the list of available files as a JSON response
            return{'available_files': self.get_available_toml_files()}
        
    # LIVE MODE
    def register_socket_events_live_view(self):
        
        # Get the list of available files
        @self.socketio.on('get_channel_info', namespace='/')
        def get_channel_data():
            print("get channel info")
            return {"channels":[ch.__dict__ for ch in self.loggerConfig.channels], "weld_mode":self.weld_mode}
        
        # Live Page Loaded
        @self.socketio.on('load_live_page', namespace='/')
        def button_start_live_page_click():
            self._handle_page_change(new_page='Live')
            print("Live Page Loaded!")
            return{'message': 'Replay Page Loaded!'}

        @self.socketio.on('btn_start_click', namespace="/")
        @self.control_auth
        def button_start_click(data):
            print('Button Start Measurement Clicked!')
            session = self._get_session(request.sid)
            if session is not None and session.role.control:
                # Notify C-Program to start measurement
                # get File Name
                textfield_value = data['measurement_name']
                print("Measurement Name", textfield_value)
                
                # limit the textfield_value to 20 characters
                textfield_value = textfield_value[:20]
                pattern = r'[\\/:*?"<>|]'
                filename = datetime.datetime.now().strftime('%y%m%d%H%M%S') + "_" + re.sub(pattern, '_', textfield_value) + ".bin"
                file_location = os.path.join(self.upload_folder, filename)
                
                print("filename", filename)
                self._hardware_socket.filename = file_location
                #self._hardware_socket.start_measurement(filename)
                
                # start live thread measurement
                self._hardware_socket.reset()
                self._hardware_connection.event_queue.put(ConnectionEvent.START)
                
                self.live_measurement_running = True
                
                    
                return {'message': 'Button Start Clicked!'}
        
            return {'message': 'Cannot start welding without control privilege!'}
        
        @self.socketio.on('btn_stop_click', namespace="/")
        @self.control_auth
        def button_stop_click():
            print('Button Stop Measurement Clicked!')
            session = self._db_session.query(Session).filter(Session.connection_id == request.sid).first()
            if session is not None and session.role.control:
            
                if (self.live_measurement_running):
                    self.stop_live_measurement()
                
                return {'message': 'Button Stop Clicked!'}
            return {'message': 'Cannot stop welding without control privilege!'}
        
        @self.socketio.on('btn_clear_click', namespace="/")
        @self.control_auth
        def button_clear_click():

            # This function will be called when the button is clicked
            print('Button Clear Clicked on the server side!')
            
            session = self._db_session.query(Session).filter(Session.connection_id == request.sid).first()
            if session is not None and session.role.control:
            
                if (self.live_measurement_running):
                    self.stop_live_measurement()
                
                # You can perform other actions here
                return {'message': 'Button Clear Clicked!'}
            
            return {'message': 'Cannot clear data without control privilege!'}
        
         
    
    # REPLAY MODE
    def register_socket_events_replay_mode(self):
        
        # Replay Replay Page
        @self.socketio.on('load_replay_page', namespace='/')
        def button_start_replay_page_click():
            self._handle_page_change(new_page='Replay')
            session = self._get_session(request.sid)

            controller = DWSessionController(self._default_channel_config, self._default_spec_config, self._default_tech_config)
            replay_mode = ReplayThread(controller, self.socketio, self.loggerConfig, session.connection_id)
            replay_mode.voltage_channel = self._voltage_channel
            replay_mode.current_channel = self._current_channel
            replay_thread = self.socketio.start_background_task(replay_mode.run)
            replay_buffer_thread = None
            self._replay_sessions[session.session_id] = [replay_mode, replay_thread, replay_buffer_thread]
                
            print("Replay Page Loaded!")
            return {'message': 'Replay Page Loaded!'}
        
        # Replay Replay Page
        @self.socketio.on('leave_replay_page', namespace='/')
        def button_stop_replay_page_click():
    
            session = self._get_session(request.sid)
             # stop replay if it is running
            if session.session_id in self._replay_sessions.keys():
                replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
                if replay_mode.isReplayRunning():
                    replay_mode.clearReplay()
                    replay_mode.resetData()
                    self.data_loaded = False
                print("clear replay on page leave")
            
           
            print("Replay Page Left!")
            return {'message': 'Replay Page Left!'}

        # Replay Start/Pause Button
        @self.socketio.on('btn_replay_start_click', namespace='/')
        def button_replay_start_click():
            session = self._get_session(request.sid)
            replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
            
            if (replay_mode.isReplayRunning()):
                replay_mode.stopReplay()
                print("Button Replay Pause Clicked!")
                return {'message': 'Button Replay Pause Clicked!', 'is_running': False}
            if (not replay_mode.isReplayRunning()):
                if self.data_loaded:
                    replay_mode.startReplay()
                    print("Button Replay Start/Pause Clicked!")
                else:
                    print("No data loaded")
                return {'message': 'Button Replay Start Clicked!', 'is_running': True}
            
        # Replay Clear Button
        @self.socketio.on('btn_replay_clear_click', namespace='/')
        def button_replay_clear_click():
            print('Button Replay Clear Clicked!')
            session = self._get_session(request.sid)
            if session.session_id in self._replay_sessions.keys():
                replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
                replay_mode.clearReplay()
            # self.data_loaded = False
            return {'message': 'Button Replay Clear Clicked!'}
        
        # Get the list of available files
        @self.socketio.on('get_files', namespace='/')
        def get_files():
            print("Get Files!")
            # Provide the list of available files as a JSON response
            return {'available_files': self.get_available_files()}
        
        # load file
        @self.socketio.on('load_file', namespace='/')
        def load_file(data):
            print("Load File!")
            file_name = data.get('file_name', '')
            page_name = data.get('page_name', '')

            session = self._get_session(request.sid)
            if session is not None:
                replay_instances = self._replay_sessions.get(session.session_id)
                if replay_instances is not None:
                    replay_mode, replay_thread, replay_buffer_thread = replay_instances
                    if replay_mode.isReplayRunning():
                        replay_mode.clearReplay()
                        replay_mode.resetData()
                        self.data_loaded = False

                print("page name", page_name)
                
                # get file path
                file_path = os.path.join(self.upload_folder, file_name)
                    
                # distinguish file type according to date created
                target_date = '2024-02-28'
                # check date of file
                if (file_created_before(file_path, target_date)):
                    print("File created before ", target_date)
                    legal_data = replay_mode.load_data_old(file_path)
                    self.sensor='HKS'
                else:
                    print("File created after ", target_date)
                    if (page_name == 'replay'):
                        # legal_data, self.loggerConfig = self.replayMode.load_data(file_path)
                        if replay_buffer_thread is not None:
                            replay_mode.stop_buffered_load()
                            replay_buffer_thread.join()
                        replay_buffer_thread = self.socketio.start_background_task(replay_mode.load_data_buffered, file_path)
                        self._replay_sessions[session.session_id] = [replay_mode, replay_thread, replay_buffer_thread]
                        
                        legal_data = True
                    else:
                        
                        # 
                        legal_data, self.loggerConfig = self.overviewMode.load_data(file_path)
                        
                        # # send data to client
                        self.overviewMode.sendData()
                        
                        # run algo
                        self.overviewMode.runAlgo()
                        
                    
                # notify legality of data
                if legal_data:
                    print("Data is legal")
                else:
                    print("Data is not legal")
                
                self.data_loaded = True
                # send status and also channel info
                self.socketio.emit('update_status', {'data': legal_data}, namespace='/', to=session.connection_id)
                # send channel info
                self.socketio.emit('update_channel_info', {'channels':[ch.__dict__ for ch in self.loggerConfig.channels]}, namespace='/', to=session.connection_id)
                
                return {'message': f'Textfield Value: {file_name}'}
        
        # Speed selected
        @self.socketio.on('speed_select', namespace='/')
        def speed_selected(replay_speed):
            print("selected speed", replay_speed)
            session = self._get_session(request.sid)
            if session.session_id in self._replay_sessions.keys():
                replay_mode, replay_thread, replay_buffer_thread = self._replay_sessions.get(session.session_id)
                replay_mode.setReplaySpeed(replay_speed)
            return {'message': f'Textfield Value: {replay_speed}'}
                
                
     # File Transfer
    def register_socket_events_file_transfer(self):
        
         # Load file transfer Page
        @self.socketio.on('load_file_page', namespace='/')
        def button_start_file_page_click():
            self._handle_page_change(new_page='Files')
                
            print("File Page Loaded!")
            return {'message': 'File Page Loaded!'}
        
         # Get the list of available files
        @self.socketio.on('get_drives', namespace='/')
        def get_usb_drives():
  
            print("Get Drives!")
            # Provide the list of available files as a JcSON response
            list_of_drives = self.list_usb_drives()
            print(len(list_of_drives))
            
                
            return {'available_drives': self.list_usb_drives()}
        
        # Get the list of available files
        @self.socketio.on('get_files_file_transfer', namespace='/')
        def get_files_file_transfer():
            print("Get Files for file transfer!")
            # Provide the list of available files as a JSON response
            return {'available_files': self.get_available_transfer_files()}
        
        @self.socketio.on('copy_files', namespace='/')
        def handle_selected_values(data):
            #data = request.get_json()
            sid = data.get('sid', None)
            selected_values = data.get('selectedValues', [])
            copied_files = []
            
            if self.usb_drive == "":
                print("No USB Drive selected")
                return {'error': 'No USB Drive selected!'}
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
                            namespace='/'
                        )
                        eventlet.sleep(0)  # yield control to allow for update to be sent


            # Return a response if necessary
            print("files copied")
            
            return {'message': copied_files}
        
        @self.socketio.on('remove_files', namespace='/')
        @self.control_auth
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
            
            return {'message': removed_files}
        
         # File selected
        @self.socketio.on('select_drive', namespace='/')
        def select_drive(textfield_value):
            print('Drive selected!')
            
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
            
            return {'message': usb_files}
        
           # Overview Page
    def register_socket_events_overview(self):
        
         # Load Home Page
        @self.socketio.on('load_overview_page', namespace='/')
        def button_start_overview_page_click():
            self._handle_page_change(new_page='Overview')
            
            print("Overview Page Loaded!")

            return {'message': 'Overview Page Loaded!'}  
                      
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
    
    def get_available_transfer_files(self):
        return sorted([f for f in os.listdir(self.upload_folder) if os.path.isfile(os.path.join(self.upload_folder, f)) and (f.endswith('.toml') or f.endswith('.bin') or f.endswith('.txt')) ])
    
    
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
        
        self._hardware_connection.event_queue.put(ConnectionEvent.STOP)
        #self._hardware_socket.stop_measurement()
        
        # stop live thread measurement
        # self.live_mode.stopMeasurement()
        
        self.live_measurement_running = False

   
            
# if __name__ == '__main__':
#     # load configuration
#     with open("config.toml", 'r') as f:
#         config = toml.load(f)
        
#     upload_folder = r'E:\temp\example_data'
#     app = Webserver(upload_folder, config)
    

#     # # Handle termination signal
#     # def signal_handler(sig, frame):
#     #     app.stop()
        
#     # signal.signal(signal.SIGINT, signal_handler)  
    
#     app.run()
    
