from typing import Callable, Dict, Optional
from enum import Enum
from DW_Controller.jc_client import JCClient
import time
import queue

class ConnectionState(Enum):
    IDLE = 'idle'
    CONNECT = 'connecting'
    CONNECTED = 'connected'
    CONFIGURE = 'configureing'
    START = 'start'
    RUNNING = 'running'
    STOP = 'stopping'
    ERROR = 'error'

class ConnectionEvent(Enum):
    CONNECT = 'connect'
    CONNECTED = 'connected'
    DISCONNECT = 'disconnect'
    CONFIGURE = 'configure'
    CONFIGURED = 'configured'
    START = 'start'
    STARTED = 'started'
    STOP = 'stop'
    STOPPED = 'stopped'
    RESET = 'reset'
    ERROR = 'error'

class State:
    def __init__(self, name: ConnectionState, on_enter: Callable, on_exec: Callable, on_exit: Callable, guard: Callable):
        self._name = name
        self.on_enter = on_enter
        self.on_exec = on_exec
        self.on_exit = on_exit
        self.guard = guard
        self.transitions: Dict[ConnectionEvent, tuple[Callable, ConnectionState]] = {}

    def add_transition(self, event: ConnectionEvent, target_state: ConnectionState,):
        self.transitions[event] = target_state

class StateMachine:

    def __init__(self, connection_client: JCClient, connection_controller):
        self.event_queue = queue.Queue()
        self._current_state: Optional[State] = None
        self._connection_client = connection_client
        self._connection_controller = connection_controller
        self._state_entry_time: Optional[float] = None
        self._states: Dict[ConnectionState, State]={
            ConnectionState.IDLE: State(
                ConnectionState.IDLE, on_enter=self._on_idle_enter, on_exec=self._on_idle_exec, on_exit=self._on_idle_exit, guard=self._on_idle_guard
            ),
            ConnectionState.CONNECT: State(
                ConnectionState.CONNECT, on_enter=self._on_connect_enter, on_exec=self._on_connect_exec, on_exit=self._on_connect_exit, guard=self._on_connect_guard
            ),
            ConnectionState.CONNECTED: State(
                ConnectionState.CONNECTED, on_enter=self._on_connected_enter, on_exec=self._on_connected_exec, on_exit=self._on_connected_exit, guard=self._on_connected_guard
            ),
            ConnectionState.CONFIGURE: State(
                ConnectionState.CONFIGURE, on_enter=self._on_configure_enter, on_exec=self._on_configure_exec, on_exit=self._on_configure_exit, guard=self._on_configure_guard
            ),
            ConnectionState.START: State(
                ConnectionState.START, on_enter=self._on_start_enter, on_exec=self._on_start_exec, on_exit=self._on_start_exit, guard=self._on_start_guard
            ),
            ConnectionState.RUNNING: State(
                ConnectionState.RUNNING, on_enter=self._on_running_enter, on_exec=self._on_running_exec, on_exit=self._on_running_exit, guard=self._on_running_guard
            ),
            ConnectionState.STOP: State(
                ConnectionState.STOP, on_enter=self._on_stop_enter, on_exec=self._on_stop_exec, on_exit=self._on_stop_exit, guard=self._on_stop_guard
            ),
            ConnectionState.ERROR: State(
                ConnectionState.ERROR, on_enter=self._on_error_enter, on_exec=self._on_error_exec, on_exit=self._on_error_exit, guard=self._on_error_guard
            ),
        }
        self._states[ConnectionState.IDLE].add_transition(ConnectionEvent.CONNECT, ConnectionState.CONNECT)

        self._states[ConnectionState.CONNECT].add_transition(ConnectionEvent.CONNECTED, ConnectionState.CONNECTED)
        self._states[ConnectionState.CONNECT].add_transition(ConnectionEvent.DISCONNECT, ConnectionState.IDLE)

        self._states[ConnectionState.CONNECTED].add_transition(ConnectionEvent.CONFIGURE, ConnectionState.CONFIGURE)
        self._states[ConnectionState.CONNECTED].add_transition(ConnectionEvent.DISCONNECT, ConnectionState.IDLE)
        self._states[ConnectionState.CONNECTED].add_transition(ConnectionEvent.START, ConnectionState.START)

        self._states[ConnectionState.CONFIGURE].add_transition(ConnectionEvent.CONFIGURED, ConnectionState.CONNECTED)

        self._states[ConnectionState.START].add_transition(ConnectionEvent.STARTED, ConnectionState.RUNNING)

        self._states[ConnectionState.RUNNING].add_transition(ConnectionEvent.ERROR, ConnectionState.ERROR)
        self._states[ConnectionState.RUNNING].add_transition(ConnectionEvent.STOP, ConnectionState.STOP)

        self._states[ConnectionState.STOP].add_transition(ConnectionEvent.STOPPED, ConnectionState.CONNECTED)

        self._states[ConnectionState.ERROR].add_transition(ConnectionEvent.RESET, ConnectionState.IDLE)

    @property
    def current_state(self) -> ConnectionState:
        return self._current_state

    @current_state.setter
    def current_state(self, new_state: ConnectionState):
        self._current_state = self._states.get(new_state)
        if self._current_state and self._current_state.on_enter:
            self._current_state.on_enter()
        self._state_entry_time = time.time()
    
    def dispatch(self, event: ConnectionEvent):
        if not self._current_state:
            raise RuntimeError("State machine has no current state.")
        
        else:
            self._state_entry_time = time.time()

        next_state = self._current_state.transitions.get(event, None)
        if next_state is not None:
            target_state = self._states.get(next_state)
            if target_state and target_state.guard and not target_state.guard(): # check that guard function is implemented and guard condition is not met
                return -1, f"Condition for changing connection to state '{target_state.value}' through event '{event.value}' was not met"
            
            if self._current_state.on_exit:
                self._current_state.on_exit()

            self._current_state = target_state
            self._connection_client.on_connection_state_change(self._current_state._name)

            if self._current_state.on_enter:
                self._current_state.on_enter()

            return 0, f"Event transition successful."

        else:
            return -1, f"Event '{event.value}' has no defined action in state '{self._current_state._name.value}'"

    def update(self):
        if self._current_state and self._current_state.on_exec:
            self._current_state.on_exec()

        else:
            print(f"No current state or no action defined for current state of '{self._current_state.value}'")


    #=======================================================
    # IDLE state functions
    #=======================================================

    def _on_idle_enter(self):
        print("[IDLE] enter state")
        if self._connection_client and self._connection_client.connected:
            print("\tDisconnecting Client")
            self._connection_client.close()

    def _on_idle_exec(self):
        print("[IDLE] execute state")


    def _on_idle_exit(self):
        print("[IDLE] exit state")
    
    def _on_idle_guard(self) -> bool:
        print("[IDLE] guard")
        return True

    #=======================================================
    # CONNECT state functions
    #=======================================================

    def _on_connect_enter(self):
        print("[CONNECT] enter state")
        if self._connection_client and not self._connection_client.connected:
            self._connection_client.connect()

    def _on_connect_exec(self):
        print("[CONNECT] execute state")
        if self._connection_client and self._connection_client.connected:
            self.dispatch(ConnectionEvent.CONNECTED)
        elapsed_time = time.time() - self._state_entry_time
        if elapsed_time > 5.0:  # timeout after 5 seconds
            self.dispatch(ConnectionEvent.DISCONNECT)

    def _on_connect_exit(self):
        print("[CONNECT] exit state")
    
    def _on_connect_guard(self) -> bool:
        print("[CONNECT] guard")
        if self._connection_client and self._connection_client.connected:
            print("\tClient already connected.")
            return False
        
        elif not self._connection_client:
            print("\tClient not defined.")
            return False
        
        else:
            return True

    #=======================================================
    # CONNECTED state functions
    #=======================================================

    def _on_connected_enter(self):
        print("[CONNECTED] enter state")
        try:
            print("\tQuery information of device.")
            self._connection_client.query_info()
        except Exception as e:
            self.dispatch(ConnectionEvent.ERROR)

    def _on_connected_exec(self):
        print("[CONNECTED] execute state")
        if self._connection_client and not self._connection_client.connected:
            print("\tClient disconnected.")
            self.dispatch(ConnectionEvent.DISCONNECT)

        if self._connection_client.blReceiveInfo:
            self._connection_client.blReceiveInfo = False
            self._connection_controller.update_device_info()
            print("\tNew information recieved from device.")

    def _on_connected_exit(self):
        print("[CONNECTED] exit state")
    
    def _on_connected_guard(self) -> bool:
        print("[CONNECTED] guard")
        return True

    #=======================================================
    # CONFIGURE state functions
    #=======================================================

    def _on_configure_enter(self):
        print("[CONFIGURE] enter state")
        if self._connection_client and self._connection_client.connected:
            self._connection_client.set_recipe(self._connection_controller.spectrometer_settings)

    def _on_configure_exec(self):
        print("[CONFIGURE] execute state")

        if self._connection_client and self._connection_client.blReceiveACK:
            self._connection_client.blReceiveACK = False
            print("\tConfiguration successful")
            self.dispatch(ConnectionEvent.CONFIGURED)

    def _on_configure_exit(self):
        print("[CONFIGURE] exit state")
    
    def _on_configure_guard(self) -> bool:
        print("[CONFIGURE] guard")
        return True

    #=======================================================
    # START state functions
    #=======================================================

    def _on_start_enter(self):
        print("[START] enter state")
        self._connection_client.start_measurement()

    def _on_start_exec(self):
        print("[START] execute state")
        if self._connection_client and self._connection_client.connected:
            self._connection_client.blReceiveACK = False
            self.dispatch(ConnectionEvent.STARTED)

    def _on_start_exit(self):
        print("[START] exit state")
    
    def _on_start_guard(self) -> bool:
        print("[START] guard")
        if self._connection_client and self._connection_client.connected:
            return True
        else:
            print("\tClient not connected, cannot start running")
            return False

    #=======================================================
    # RUNNING state functions
    #=======================================================

    def _on_running_enter(self):
        print("[RUNNING] enter state")
        try:
            self._connection_client.query_info()

            if self._connection_client and self._connection_client.binaryFile:
                self._connection_client.binaryFile.close()
                self._connection_client.binaryFile = None

            self._connection_client.open_binary_file()
        except Exception as e:
            print(f"[RUNNING] Error opening binary file: {e}")
            self.dispatch(ConnectionEvent.ERROR)

    def _on_running_exec(self):
        print("[RUNNING] execute state")
        if self._connection_client.blReceiveInfo:
            self._connection_client.blReceiveInfo = False
            print("\tNew information revieved from device")

    def _on_running_exit(self):
        print("[RUNNING] exit state")

        if self._connection_client and self._connection_client.binaryFile:
            self._connection_client.binaryFile.close()
            self._connection_client.binaryFile = None
            print("\tClosed binary file.")
    
    def _on_running_guard(self) -> bool:
        print("[RUNNING] guard")
        if self._connection_client and self._connection_client.connected:
            return True
        else:
            print("\tClient not conected, cannot start running.")
            return False

    #=======================================================
    # STOP state functions
    #=======================================================

    def _on_stop_enter(self):
        print("[STOP] enter state")
        self._connection_client.stop_measurement()

    def _on_stop_exec(self):
        print("[STOP] execute state")
        if self._connection_client and self._connection_client.blReceiveACK:
            self._connection_client.blReceiveACK = False
            print("\tStop successful.")
            self.dispatch(ConnectionEvent.STOPPED)

    def _on_stop_exit(self):
        print("[STOP] exit state")
    
    def _on_stop_guard(self) -> bool:
        print("[STOP] guard")
        if self._connection_client and self._connection_client.connected:
            return True
        else:
            print("\tClient not conected, cannot start running.")
            return False

    #=======================================================
    # ERROR state functions
    #=======================================================

    def _on_error_enter(self):
        print("[ERROR] enter state")

    def _on_error_exec(self):
        print("[ERROR] execute state")

    def _on_error_exit(self):
        print("[ERROR] exit state")
    
    def _on_error_guard(self) -> bool:
        print("[ERROR] guard")
        return True
