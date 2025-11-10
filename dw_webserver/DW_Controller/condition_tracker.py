from flask_socketio import SocketIO, emit
import copy
import time
import numpy as np
from datetime import datetime

class ConditionTracker():
    
    def __init__(self,model, socketio=None, connection_id=None):
        self.model = model
        self.conditions = [] # list of conditions
        self.conditions.append({'ASA': 0, 'AON': 0, 'ASL': 0, 'ASM': 0, 'AST': 0, 'ASF': 0, 'IMO': 0, 'POL': 0, 'AUA':0, 'TUR':0, 'GCI':0, 'GFR':0, 'ASQ':0, 'ASQT':0})
        self.socketio = socketio
        self._connection_id = connection_id
        self.index = 0
        self.delta_t = 0.025
        self.hold_time = 1
        self.hold = 0
        
    def add_condition(self, condition):
        self.conditions.append(copy.deepcopy(condition))
    
    def reset_conditions(self):
        self.index = 0;
        self.conditions = []
        print("Condition reset")
        self.conditions.append(copy.deepcopy({'ASA': 0, 'AON': 0, 'ASL': 0, 'ASM': 0, 'AST': 0, 'ASF': 0, 'IMO': 0, 'POL': 0, 'AUA':0, 'TUR':0, 'GCI':0, 'GFR':0, 'ASQ':0, 'ASQT':0, 'SPC':0}))
        if (self.socketio != None):
            self.socketio.emit('update_status_ASA', {'data': self.conditions[-1]['ASA']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_AON', {'data': self.conditions[-1]['AON']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_ASL', {'data': self.conditions[-1]['ASL']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_ASM', {'data': self.conditions[-1]['ASM']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_ASF', {'data': self.conditions[-1]['ASF']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_IMO', {'data': self.conditions[-1]['IMO']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_POL', {'data': self.conditions[-1]['POL']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_AUA', {'data': self.conditions[-1]['AUA']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_TUR', {'data': self.conditions[-1]['TUR']}, namespace='/', to=self._connection_id)
            self.socketio.emit('update_status_SPC', {'data': self.conditions[-1]['SPC']}, namespace='/', to=self._connection_id)
        
        
    def check_condition_changed(self):
        
        current_time = datetime.now()
        formatted_time = current_time.strftime('%Y-%m-%d %H:%M:%S')
        some_conditions_changed = False
        self.index+=1
        
        
        
         # check if GFR has changed
        if self.conditions[-1]['GFR'] != self.conditions[-2]['GFR']:
            some_conditions_changed = True
            print(f"GFR changed from {self.conditions[-2]['GFR']} to {self.conditions[-1]['GFR']}")
            if (self.socketio != None):
                if (self.conditions[-1]['GFR']== 1):
                    send_string = formatted_time + " " + "Good gas flow rate"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#d7f2f3'}, namespace='/', to=self._connection_id)
                elif (self.conditions[-1]['GFR']==2):
                    send_string = formatted_time + " " + "High gas flow rate"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#FBCEB1'}, namespace='/', to=self._connection_id)
                elif (self.conditions[-1]['GFR']==3):
                    send_string = formatted_time + " " + "To high gas Flow Rate"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#f1807e'}, namespace='/', to=self._connection_id)
        
        # check if ASQ has changed
        if self.conditions[-1]['ASQ'] != self.conditions[-2]['ASQ']:
            some_conditions_changed = True
            print(f"ASQ changed from {self.conditions[-2]['ASQ']} to {self.conditions[-1]['ASQ']}")
            if (self.socketio != None):
                if (self.conditions[-1]['ASQ']>0):
                    if (self.conditions[-1]['ASQ']<= 0.085):
                        send_string = formatted_time + " " + "Good arc start detected (" + str(self.conditions[-1]['ASQ']) + ")"
                        self.socketio.emit('update_dashboard', {'data': send_string,'color':'#d7f2f3'}, namespace='/', to=self._connection_id)
                    elif (self.conditions[-1]['ASQ']> 0.085):
                        send_string = formatted_time + " " + "Bad arc start detected (" + str(self.conditions[-1]['ASQ']) + ")"
                        self.socketio.emit('update_dashboard', {'data': send_string,'color':'#f1807e'}, namespace='/', to=self._connection_id)
               
        # check if ASQT has changed
        if self.conditions[-1]['ASQT'] != self.conditions[-2]['ASQT']:
            some_conditions_changed = True
            print(f"ASQT changed from {self.conditions[-2]['ASQT']} to {self.conditions[-1]['ASQT']}")
            if (self.socketio != None):
                if (self.conditions[-1]['ASQT']>0):
                    if (self.conditions[-1]['ASQT']<= 3.5):
                        send_string = formatted_time + " " + "Good arc start detected (" + str(self.conditions[-1]['ASQT']) + ")"
                        self.socketio.emit('update_dashboard', {'data': send_string,'color':'#d7f2f3'}, namespace='/', to=self._connection_id)
                    elif (self.conditions[-1]['ASQT']> 3.5):
                        send_string = formatted_time + " " + "Bad arc start detected (" + str(self.conditions[-1]['ASQT']) + ")"
                        self.socketio.emit('update_dashboard', {'data': send_string,'color':'#f1807e'}, namespace='/', to=self._connection_id)

        # check if gci has changed
        if self.conditions[-1]['GCI'] != self.conditions[-2]['GCI']:
            some_conditions_changed = True
            print(f"GCI changed from {self.conditions[-2]['GCI']} to {self.conditions[-1]['GCI']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_GCI', {'data': self.conditions[-1]['GCI']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['GCI'] == 1):
                    send_string = formatted_time + " " + "Gas Coverage Error"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#f1807e'}, namespace='/', to=self._connection_id)

        # check if asa has changed
        if self.conditions[-1]['ASA'] != self.conditions[-2]['ASA']:
            some_conditions_changed = True
            print(f"ASA changed from {self.conditions[-2]['ASA']} to {self.conditions[-1]['ASA']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASA', {'data': self.conditions[-1]['ASA']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['ASA'] == 1):
                    send_string = formatted_time + " " + "Arc Start Attempt"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
                    
            
        
        if self.conditions[-1]['AON'] != self.conditions[-2]['AON']:
            some_conditions_changed = True
            print(f"AON changed from {self.conditions[-2]['AON']} to {self.conditions[-1]['AON']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASL', {'data': self.conditions[-1]['AON']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['AON'] == 1):
                    send_string = formatted_time + " " + "Arc On"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#d7f2f3'}, namespace='/', to=self._connection_id)
        
        if self.conditions[-1]['ASL'] != self.conditions[-2]['ASL']:
            some_conditions_changed = True
            print(f"ASL changed from {self.conditions[-2]['ASL']} to {self.conditions[-1]['ASL']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASL', {'data': self.conditions[-1]['ASL']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['ASL'] == 1):
                    send_string = formatted_time + " " + "Arc Stable"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#d7f2f3'}, namespace='/', to=self._connection_id)
            
        if self.conditions[-1]['ASM'] != self.conditions[-2]['ASM']:
            some_conditions_changed = True
            print(f"ASM changed from {self.conditions[-2]['ASM']} to {self.conditions[-1]['ASM']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_ASM', {'data': self.conditions[-1]['ASM']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['ASM'] == 1):
                    send_string = formatted_time + " " + "Arc Start Method: HF"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
                elif(self.conditions[-1]['ASM']==2):
                    send_string = formatted_time + " " + "Arc Start Method: Touch Start"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
        
        if self.conditions[-1]['ASF'] != self.conditions[-2]['ASF']:
            some_conditions_changed = True
            print(f"ASF changed from {self.conditions[-2]['ASF']} to {self.conditions[-1]['ASF']}") 
            if (self.socketio != None):
                self.socketio.emit('update_status_ASF', {'data': self.conditions[-1]['ASF']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['ASF'] == 1):
                    send_string = formatted_time + " " + "Arc Start Failure"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#f1807e'}, namespace='/', to=self._connection_id)
        
        if self.conditions[-1]['IMO'] != self.conditions[-2]['IMO']:
            some_conditions_changed = True
            print(f"IMO changed from {self.conditions[-2]['IMO']} to {self.conditions[-1]['IMO']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_IMO', {'data': self.conditions[-1]['IMO']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['IMO'] == 1):
                    send_string = formatted_time + " " + "Current Mode: DC"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
                elif(self.conditions[-1]['IMO']==2):
                    send_string = formatted_time + " " + "Current Mode: AC"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
        
        if self.conditions[-1]['POL'] != self.conditions[-2]['POL']:
            some_conditions_changed = True
            print(f"POL changed from {self.conditions[-2]['POL']} to {self.conditions[-1]['POL']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_POL', {'data': self.conditions[-1]['POL']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['POL'] == 1):
                    send_string = formatted_time + " " + "Polarity: DCEN"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
                elif(self.conditions[-1]['POL']==2):
                    send_string = formatted_time + " " + "Polarity: DCEP"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
            
        if self.conditions[-1]['AUA'] != self.conditions[-2]['AUA']:
            some_conditions_changed = True
            print(f"AUA changed from {self.conditions[-2]['AUA']} to {self.conditions[-1]['AUA']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_AUA', {'data': self.conditions[-1]['AUA']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['AUA'] == 1):
                    send_string = formatted_time + " " + "Low Arc Voltage"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
                elif(self.conditions[-1]['AUA']==2):
                    send_string = formatted_time + " " + "High Arc Voltage"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)

        if self.conditions[-1]['SPC'] != self.conditions[-2]['SPC']:
            some_conditions_changed = True
            print(f"SPC changed from {self.conditions[-2]['SPC']} to {self.conditions[-1]['SPC']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_SPC', {'data': self.conditions[-1]['SPC']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['SPC'] > 1):
                    tracked_vars = ["Low Pulse Voltage", "High Pulse Voltage", "Low Pulse Current", "High Pulse Current", "Low Pulse Time", "High Pulse Time", "Voltage", "Current", "velocity"]
                    out_of_spec_filter = [x == '1' for x in format(self.conditions[-1]['SPC'], 'b')][::-1][1:]  # format(x, 'b') tuns to big endian, --> invert and lose first bit that indicates general status.
                    vars_out_of_spec = [v for (i, v) in zip(out_of_spec_filter, tracked_vars) if i]
                    send_string = formatted_time + " " + "Out of Specification: " + ', '.join(vars_out_of_spec)
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#FBCEB1'}, namespace='/', to=self._connection_id)
                elif(self.conditions[-1]['SPC']==1):
                    send_string = formatted_time + " " + "In Specification"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#c0c0c0'}, namespace='/', to=self._connection_id)
                elif(self.conditions[-1]['SPC']==0):
                    pass  # specification reset, no message needed as reset command is given via update_status_SPC
                else:
                    send_string = formatted_time + " " + "Out of Specification: unknown"
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#FBCEB1'}, namespace='/', to=self._connection_id)

        
        if self.conditions[-1]['TUR'] != self.conditions[-2]['TUR']:
            some_conditions_changed = True
            print(f"TUR changed from {self.conditions[-2]['TUR']} to {self.conditions[-1]['TUR']}")
            if (self.socketio != None):
                self.socketio.emit('update_status_TUR', {'data': self.conditions[-1]['TUR']}, namespace='/', to=self._connection_id)
                
                if (self.conditions[-1]['TUR'] == 1):
                    if (len(self.model.dw_algorithm.loc)>0):
                        send_string = formatted_time + " " + "Turbulence"+ " " + str(np.round(self.index*self.delta_t,1)) + "s/" + str(np.round(self.model.dw_algorithm.loc[-1],0)) +"mm";
                    else:
                        send_string = formatted_time + " " + "Turbulence"+ " " + str(np.round(self.index*self.delta_t,1))
                    self.socketio.emit('update_dashboard', {'data': send_string,'color':'#f1807e'}, namespace='/', to=self._connection_id)

                    
        if self.hold == 1:
            if (self.hold_time<=0):
                self.hold = 0
                self.hold_time = 1
                self.socketio.emit('update_status_TUR', {'data': 0}, namespace='/', to=self._connection_id) # reset Turbulence status
                time_elapsed = np.round(self.index*self.delta_t,2)
                print(f" time {time_elapsed} reset TUR")
            else:
                self.hold_time = self.hold_time - self.delta_t
            
        return some_conditions_changed
   
        
