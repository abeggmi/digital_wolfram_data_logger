from flask_socketio import SocketIO, emit
import copy


class ConditionTracker():
    
    def __init__(self, socketio=None):
        self.conditions = [] # list of conditions
        self.conditions.append({'ASA': 0, 'AON': 0, 'ASL': 0, 'ASM': 0, 'ASF': 0, 'IMO': 0, 'POL': 0, 'AUA':0, 'TUR':0})
        self.socketio = socketio
    def add_condition(self, condition):
        self.conditions.append(copy.deepcopy(condition))
    
    def reset_conditions(self):
        self.conditions = []
        
        self.conditions.append(copy.deepcopy({'ASA': 0, 'AON': 0, 'ASL': 0, 'ASM': 0, 'ASF': 0, 'IMO': 0, 'POL': 0, 'AUA':0, 'TUR':0}))
        if (self.socketio != None):
            self.socketio.emit('update_status_ASA', {'data': self.conditions[-1]['ASA']}, namespace='/test')
            self.socketio.emit('update_status_AON', {'data': self.conditions[-1]['AON']}, namespace='/test')
            self.socketio.emit('update_status_ASL', {'data': self.conditions[-1]['ASL']}, namespace='/test')
            self.socketio.emit('update_status_ASM', {'data': self.conditions[-1]['ASM']}, namespace='/test')
            self.socketio.emit('update_status_ASF', {'data': self.conditions[-1]['ASF']}, namespace='/test')
            self.socketio.emit('update_status_IMO', {'data': self.conditions[-1]['IMO']}, namespace='/test')
            self.socketio.emit('update_status_POL', {'data': self.conditions[-1]['POL']}, namespace='/test')
            self.socketio.emit('update_status_AUA', {'data': self.conditions[-1]['AUA']}, namespace='/test')
            self.socketio.emit('update_status_TUR', {'data': self.conditions[-1]['TUR']}, namespace='/test')
        
        
    def check_condition_changed(self):
        some_conditions_changed = False
        # check if asa has changed
        if self.conditions[-1]['ASA'] != self.conditions[-2]['ASA']:
            some_conditions_changed = True
            print(f"ASA changed from {self.conditions[-2]['ASA']} to {self.conditions[-1]['ASA']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASA', {'data': self.conditions[-1]['ASA']}, namespace='/test')
        
        if self.conditions[-1]['AON'] != self.conditions[-2]['AON']:
            some_conditions_changed = True
            print(f"AON changed from {self.conditions[-2]['AON']} to {self.conditions[-1]['AON']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_AON', {'data': self.conditions[-1]['AON']}, namespace='/test')
        
        if self.conditions[-1]['ASL'] != self.conditions[-2]['ASL']:
            some_conditions_changed = True
            print(f"ASL changed from {self.conditions[-2]['ASL']} to {self.conditions[-1]['ASL']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASL', {'data': self.conditions[-1]['ASL']}, namespace='/test')
            
        if self.conditions[-1]['ASM'] != self.conditions[-2]['ASM']:
            some_conditions_changed = True
            print(f"ASM changed from {self.conditions[-2]['ASM']} to {self.conditions[-1]['ASM']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASM', {'data': self.conditions[-1]['ASM']}, namespace='/test')
        
        if self.conditions[-1]['ASF'] != self.conditions[-2]['ASF']:
            some_conditions_changed = True
            print(f"ASF changed from {self.conditions[-2]['ASF']} to {self.conditions[-1]['ASF']}") 
            if (self.socketio != None):
                self.socketio.emit('update_status_ASF', {'data': self.conditions[-1]['ASF']}, namespace='/test')
        
        if self.conditions[-1]['IMO'] != self.conditions[-2]['IMO']:
            some_conditions_changed = True
            print(f"IMO changed from {self.conditions[-2]['IMO']} to {self.conditions[-1]['IMO']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_IMO', {'data': self.conditions[-1]['IMO']}, namespace='/test')
        
        if self.conditions[-1]['POL'] != self.conditions[-2]['POL']:
            some_conditions_changed = True
            print(f"POL changed from {self.conditions[-2]['POL']} to {self.conditions[-1]['POL']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_POL', {'data': self.conditions[-1]['POL']}, namespace='/test')
            
        if self.conditions[-1]['AUA'] != self.conditions[-2]['AUA']:
            some_conditions_changed = True
            print(f"AUA changed from {self.conditions[-2]['AUA']} to {self.conditions[-1]['AUA']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_AUA', {'data': self.conditions[-1]['AUA']}, namespace='/test')
        
        if self.conditions[-1]['TUR'] != self.conditions[-2]['TUR']:
            some_conditions_changed = True
            print(f"TUR changed from {self.conditions[-2]['TUR']} to {self.conditions[-1]['TUR']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_TUR', {'data': self.conditions[-1]['TUR']}, namespace='/test')
            
        return some_conditions_changed
   
        
