import eventlet
eventlet.monkey_patch()
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import random
import threading
import time
import numpy as np
import socket
import struct
from load_data import load_data, load_data_old
import os
import sys
sys.path.append('./DW_Classes')
from DW_Classes.DW_Condition_Classes import DataHandler
from load_data import file_created_before
import argparse
from  scipy import signal
import psutil
import shutil
from load_data import ChannelDataContainer
from condition_tracker import ConditionTracker
app = Flask(__name__)
socketio = SocketIO(app)

# Parameters
nr_of_datapoints = 500

# Parameters and Variables for Replay Mode
UPLOAD_FOLDER = 'C:/Users/Mirjam/work/example_data/'  # Set the fixed path on the server
USB_DRIVE = ''

channelDataContainer = None
conditionTracker = ConditionTracker(socketio)

sensor = 'Roman'
voltage_data = None
current_data = None
emit_index = 0;
replay_running=0;
replay_thread_running = 0;
udp_thread_running = 0;
replay_speed = 0.25;
resample_factor = 4;




# Function to generate random data and emit it via WebSocket
def emit_random_data():
    global data
    data = np.zeros(nr_of_datapoints*2)
    
    # print(len(data))
    while True:
        data[0:nr_of_datapoints] = np.ones(nr_of_datapoints)*random.random();
        data[nr_of_datapoints:2*nr_of_datapoints]=np.ones(nr_of_datapoints)*random.random()*2;
        # data = [random.random() for _ in range(1000)] 
        socketio.emit('update_data', {'data': data.tolist()}, namespace='/test')
        time.sleep(0.050)  # Adjust the sleep time based on your desired update rate
        print("hello world")
        
               
#======================================================================
# GENERAL
#======================================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/plot')
def plot():
    return render_template('plot.html')

@app.route('/settings')
def settings():
    return render_template('settings.html')

@app.route('/replay')
def replay():
    return render_template('replay.html')

@app.route('/file_transfer')
def file_transfer():
    return render_template('file_transfer.html')

# SocketIO event handler
@socketio.on('connect', namespace='/test')
def handle_connect():
    print('Client connected')
    emit('update_data', {'data': 0})  # Initial data on connection
    
#======================================================================
# Live View
#======================================================================

def udp_receiver():
    # global variables
    global conditionTracker
    global sensor
    
    print("UDP Receiver started")
    # configure UDP reception
    UDP_IP = "127.0.0.1"
    UDP_PORT = 5006
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.bind((UDP_IP,UDP_PORT))
   
    
    ARRAY_SIZE = 6000 # hardcoded size of udp packets that are sent by C software

    # instantiate different objects
    channelDataContainer = ChannelDataContainer()
    conditionFinder = DataHandler()
    conditionTracker.reset_conditions()
   
    # index variables
    nr_of_receptions = 0;
    k = 0;

    # 500 values for voltage and current, 10 values for each of the other channels
    send_data = np.zeros(1080,dtype=np.float32);

    start = time.time()

    while udp_thread_running==1:
        # receive data udp data
        data, addr = sock.recvfrom(ARRAY_SIZE)
        
        #parse data
        channelDataContainer.runParsing(data, 4122)
        nr_of_receptions+=1;
        
        # get voltage and current data
        voltage_data = (np.float32(channelDataContainer.dataCH2)/25000-0.5)/(4.24*10**-3)
        current_data = np.float32(channelDataContainer.dataCH3)/25000*512.8
        
        # condition finding
        try:
            condition = conditionFinder.run(voltage_data, current_data)
            conditionTracker.add_condition(condition)
            flag = conditionTracker.check_condition_changed()
            if (flag):
                print("condition for time: ", nr_of_receptions*0.05, " : ", condition)
                print("=====================================")
        except:
            print("Error in condition tracker")
        

        # data preparation to send to client
        if (k==0):
            # SKALIERUNG
            if (sensor == 'Roman'):
                if (len(channelDataContainer.dataCH2)==1000):
                    send_data[0:250]=(signal.decimate(np.float32(channelDataContainer.dataCH2), 4)/25000-0.5)/(4.24*10**-3);
                if (len(channelDataContainer.dataCH3)==1000):
                    send_data[500:750]=signal.decimate(np.float32(channelDataContainer.dataCH3),4)/25000*512.8;
            else:
                if (len(channelDataContainer.dataCH2)==1000):
                    send_data[0:250]=signal.decimate(np.float32(channelDataContainer.dataCH2), 4)/250;
                if (len(channelDataContainer.dataCH3)==1000):
                    send_data[500:750]=signal.decimate(np.float32(channelDataContainer.dataCH3),4)/250;
            if (len(channelDataContainer.dataCH1)==10):
                send_data[1000:1010]=np.float32(channelDataContainer.dataCH1)/2500;
            if (len(channelDataContainer.dataCH4)==10):
                send_data[1020:1030]=np.float32(channelDataContainer.dataCH4)/2500;
            if (len(channelDataContainer.dataCH0)==10):
                send_data[1040:1050]=np.float32(channelDataContainer.dataCH0)/2500;
            if (len(channelDataContainer.dataCH7)==10):
                send_data[1060:1070]=np.float32(channelDataContainer.dataCH7)/2500;
            k+=1;
        elif (k==1):
            # SKALIERUNG
            if (sensor=='Roman'):
                if (len(channelDataContainer.dataCH2)==1000):
                    send_data[250:500]=(signal.decimate(np.float32(channelDataContainer.dataCH2), 4)/25000-0.5)/(4.24*10**-3);
                if (len(channelDataContainer.dataCH3)==1000):
                    send_data[750:1000]=signal.decimate(np.float32(channelDataContainer.dataCH3),4)/250;
            else:
                send_data[250:500]=signal.decimate(np.float32(channelDataContainer.dataCH2), 4)/250;
                send_data[750:1000]=signal.decimate(np.float32(channelDataContainer.dataCH3), 4)/250;
            if (len(channelDataContainer.dataCH1)==10):
                send_data[1010:1020]=np.float32(channelDataContainer.dataCH1)/2500;
            if (len(channelDataContainer.dataCH4)==10):
                send_data[1030:1040]=np.float32(channelDataContainer.dataCH4)/2500;
            if (len(channelDataContainer.dataCH0)==10):
                send_data[1050:1060]=np.float32(channelDataContainer.dataCH0)/2500;
            if (len(channelDataContainer.dataCH7)==10):
                send_data[1070:1080]=np.float32(channelDataContainer.dataCH7)/2500;
            k=0;

            # send data to client
            socketio.emit('update_data', {'data': send_data.tolist()}, namespace='/test')
            


 
@app.route('/btn_start_click', methods=['POST'])
def button_start_click():
    print('Button Start Measurement Clicked!')  
    
    # get File Name
    textfield_value = request.form.get('textfield', '')
    print("Measurement Name", textfield_value)
 
    # Open UDP Socket and send start message
    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:5]=b'start'
    message_buffer[5:]=textfield_value.encode()

    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
    
    # close socket
    sock.close()
    
    # start udp receiver thread
    udp_thread_running=1;
    data_thread = threading.Thread(target=udp_receiver)
    data_thread.daemon = True
    data_thread.start()
    
    
    
        
    return jsonify({'message': 'Button Start Clicked!'})


@app.route('/btn_stop_click', methods=['POST'])
def button_stop_click():
    global udp_thread_running
    
    print('Button Stop Measurement Clicked!')  
    
    # Open UDP Socket and send stop message
    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:4]=b'stop'
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
    sock.close()
    
    # stop udp receiver thread
    udp_thread_running=0;
    
    
        
    return jsonify({'message': 'Button Stop Clicked!'})

@app.route('/btn_auto_trig_click', methods=['POST'])
def button_auto_trig_click():
    
    print('Button Auto Trig Stop Clicked! State:')  
    textfield_value = request.form.get('textfield', '')
    print("Measurement Name", textfield_value)
    
    # Open UDP Socket and send auto trigger message   
    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:5]=b'autos'
    message_buffer[5:]=textfield_value.encode()
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
    sock.close()
        
    return jsonify({'message': 'Button Stop Clicked!'})
        

@app.route('/btn_clear_click', methods=['POST'])
def button_clear_click():

    # This function will be called when the button is clicked
    print('Button Clear Clicked on the server side!')
    # You can perform other actions here
    return jsonify({'message': 'Button Clear Clicked!'})   

#======================================================================
# REPLAY
#======================================================================

def get_available_files():
    # Get a list of available files in the specified directory
    return [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f)) and f.endswith('.bin')]
    # return [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))]


# emit file routine for replay mode
def emit_file_data():
    print("Hello from replay thread!")
    global emit_index
    global replay_running
    global replay_speed
    global resample_factor
    global channelDataContainer
    global conditionTracker
    nr_of_pakets = len(voltage_data)//nr_of_datapoints//resample_factor
    
    # instantiate condition finder class
    conditionFinder = DataHandler()
    conditionTracker.reset_conditions()
    
    # data container to send to client
    data = np.zeros(2*nr_of_datapoints+80)

    while(replay_thread_running==1):
        
        while(replay_running==1 and emit_index<nr_of_pakets):
            print("replay running: ", replay_running, "emit_index: ", emit_index)
            start = time.time()
            # ch2 and 3 should always be available
            data[0:nr_of_datapoints]= signal.decimate(voltage_data[emit_index*nr_of_datapoints*resample_factor:emit_index*nr_of_datapoints*resample_factor+nr_of_datapoints*resample_factor],resample_factor);
            data[nr_of_datapoints:2*nr_of_datapoints]=signal.decimate(current_data[emit_index*nr_of_datapoints*resample_factor:emit_index*nr_of_datapoints*resample_factor+nr_of_datapoints*resample_factor], resample_factor);
            if (len(channelDataContainer.dataCH1)>0):
                data[1000:1020]= np.float32(channelDataContainer.dataCH1[emit_index*20:emit_index*20+20])/2500
            if (len(channelDataContainer.dataCH4)>0):
                data[1020:1040]= np.float32(channelDataContainer.dataCH4[emit_index*20:emit_index*20+20])/2500
            if (len(channelDataContainer.dataCH0)>0):
                data[1040:1060]= np.float32(channelDataContainer.dataCH0[emit_index*20:emit_index*20+20])/2500
            if (len(channelDataContainer.dataCH7)>0):
                data[1060:1080]= np.float32(channelDataContainer.dataCH7[emit_index*20:emit_index*20+20])/2500
            
            socketio.emit('update_data_replay', {'data': data.tolist()}, namespace='/test')

            
            for i in range(2):
                offset = emit_index*nr_of_datapoints*resample_factor+i*1000
                try:
                    condition = conditionFinder.run(voltage_data[offset:offset+1000],current_data[offset:offset+1000])                
                    conditionTracker.add_condition(condition)
                    flag = conditionTracker.check_condition_changed()
                    if (flag):
                        print("condition for time: ", emit_index*0.05, " : ", condition)
                        print("=====================================")
                except:
                    print("Error in condition tracker")
                
            stop = time.time()
            elapsed_time = stop-start;
            time.sleep(0.05*1/replay_speed-elapsed_time)  # Adjust the sleep time based on your desired update rate
            
            
            emit_index+=1
            
            
        time.sleep(0.5) # to ensure yielding
                
    emit_index=0;
        
    print("Bye from replay thread");

# Get the list of available files
@app.route('/get_files', methods=['GET'])
def get_files():
    print("Get Files!")
    # Provide the list of available files as a JSON response
    return jsonify({'available_files': get_available_files()})

# Replay Start/Pause Button
@app.route('/btn_replay_start_click', methods=['POST'])
def button_replay_start_click():
    global replay_running
    
    # check if replay is running
    if (replay_running==0):
        # Start the data emission in a separate thread
        replay_running = 1
        print('Button Replay Start Clicked!')
    elif (replay_running==1):
        replay_running =0;
        print('Button Replay Pause Clicked!')
    
    return jsonify({'message': 'Button Replay Start/Pause Clicked!'})

# Replay Start/Pause Button
@app.route('/btn_replay_stop_click', methods=['POST'])
def button_replay_stop_click():
    global replay_thread_running, emit_index, replay_running
    
     
    # stop replay thread
    replay_running = 0
    emit_index = 0
    
    # 
    conditionTracker.reset_conditions()
    
    # stop replay thread
    replay_thread_running=0;
    
    time.sleep(1)
    
    
    print('Button Replay Stop Clicked! State:')
    
    
    return jsonify({'message': 'Replay Unloaded!'})


# Replay Clear Button
@app.route('/btn_replay_clear_click', methods=['POST'])
def button_replay_clear_click():
    global emit_index, replay_running
    global conditionTracker
    global replay_thread_running 
    
    # stop replay thread
    replay_running = 0
    emit_index = 0
    
    # 
    conditionTracker.reset_conditions()
    
    # stop replay thread
    replay_thread_running=0;
    
    time.sleep(1)
    
    # start replay thread
    replay_thread_running=1;
    data_thread = threading.Thread(target=emit_file_data)
    data_thread.daemon = True
    data_thread.start()
    
    

    
    
    print('Button Replay Clear Clicked!')
    return jsonify({'message': 'Button Replay Clear Clicked!'})

# Replay Back Button
@app.route('/btn_replay_back_click', methods=['POST'])
def button_replay_back_click():

    print('Button Replay Back Clicked!')
    return jsonify({'message': 'Button Replay Back Clicked!'})

# Replay Forward Button
@app.route('/btn_replay_forward_click', methods=['POST'])
def button_replay_forward_click():

    print('Button Replay Forward Clicked!')
    return jsonify({'message': 'Button Replay Forward Clicked!'})

# load file
@app.route('/load_file', methods=['POST'])
def load_file():
    print("Load File!")
    global voltage_data,current_data
    global channelDataContainer
    global replay_running
    global replay_thread_running
    global sensor
    
    # if replay is running stop replay
    if (replay_thread_running==1):
        replay_thread_running= 0;
        print("Replay Stopped")
        time.sleep(0.5)
        
    # get the file name
    textfield_value = request.form.get('textfield', '')
    
    file_path = os.path.join(UPLOAD_FOLDER, textfield_value);
    
    target_date = '2024-02-28'
  
    voltage_data=None
    current_data=None
    dusk = time.time()
    
   
    if (file_created_before(file_path, target_date)):
        print("File created before ", target_date)
        channelDataContainer, legal_data = load_data_old(file_path)
        sensor='HKS'
    else:
        print("File created after ", target_date)
        channelDataContainer, legal_data = load_data(file_path)
        
    # dawn = time.time()

    # SKALIERUNG   
    if (sensor=='Roman'):
        voltage_data = (np.float32(channelDataContainer.dataCH2)/25000-0.5)/(4.24*10**-3)
        current_data = np.float32(channelDataContainer.dataCH3)/25000*512.8
    else:
        voltage_data = np.float32(channelDataContainer.dataCH2)/250
        current_data = np.float32(channelDataContainer.dataCH3)/250


    
    # notify legality of data
    if legal_data:
        status = "Data is legal"
        print("Data is legal")
    else:
        status = "Data is not legal"
        print("Data is not legal")

    socketio.emit('update_status', {'data': legal_data}, namespace='/test')
    
    # start replay thread
    replay_thread_running=1;
    dusk = time.time()
    data_thread = threading.Thread(target=emit_file_data)
    data_thread.daemon = True
    data_thread.start()
    dawn = time.time()

    return jsonify({'message': f'Textfield Value: {textfield_value}'})  
    
# File selected
@app.route('/file_selected', methods=['POST'])
def file_selected():
    
    print('File Selected! State:')
    
    textfield_value = request.form.get('textfield', '')
    
    print("measurement Name", textfield_value)
    return jsonify({'message': f'Textfield Value: {textfield_value}'})  

# Speed selected
@app.route('/speed_select', methods=['POST'])
def speed_selected():
    global replay_speed
    
    print('Speed Select:')
    
    textfield_value = request.form.get('textfield', '')
    replay_speed = float(textfield_value)
    print("selected speed", replay_speed)
    return jsonify({'message': f'Textfield Value: {textfield_value}'})  

#======================================================================
# FILE TRANSFER
#=====================================================================
def list_usb_drives():
    usb_drives = []

    for partition in psutil.disk_partitions():
        if 'removable' in partition.opts or 'usb' in partition.opts:
            usb_drives.append(partition.device)
        if partition.mountpoint.startswith('/media'):
            usb_drives.append(partition.mountpoint)

    return usb_drives

# Get the list of available files
@app.route('/get_drives', methods=['GET'])
def get_usb_drives():
    global USB_DRIVE
    print("Get Drives!")
    # Provide the list of available files as a JcSON response
    list_of_drives = list_usb_drives()
    print(len(list_of_drives))
    
    USB_DRIVE = ''

        
    return jsonify({'available_drives': list_usb_drives()})

def copy_file_safely(source_path, destination_path):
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

@app.route('/copy_files', methods=['POST'])
def handle_selected_values():
    data = request.get_json()
    selected_values = data.get('selectedValues', [])
    copied_files = []
    
    print(selected_values)
    
    if USB_DRIVE == "":
        print("No USB Drive selected")
        return jsonify({'error': 'No USB Drive selected!'})
    else:
        # copy selected files to USB drive
        for file in selected_values:
            
            if (copy_file_safely(os.path.join(UPLOAD_FOLDER, file), USB_DRIVE)):
                copied_files.append(file)


    # Return a response if necessary
    
    return jsonify({'message': copied_files})

# File selected
@app.route('/select_drive', methods=['POST'])
def select_drive():
    global USB_DRIVE
    print('Drive selected!')
    
    textfield_value = request.form.get('textfield', '')
    
    print("usb drive ", textfield_value)
    USB_DRIVE= textfield_value
    
    # check if USB_Drive is valid
    if os.path.isdir(USB_DRIVE):
        print("USB Drive is valid")
        
        # get list of all binary files in USB Drive
        usb_files = [f for f in os.listdir(USB_DRIVE) if os.path.isfile(os.path.join(USB_DRIVE, f)) and f.endswith('.bin')]
        print(usb_files)
        
    else:
        print("USB Drive is not valid")
    
    return jsonify({'message': usb_files})  

#======================================================================
# SETTINGS
#=====================================================================
# Speed selected
@app.route('/sensor_select', methods=['POST'])
def sensor_selected():
    global sensor
    

    
    sensor = request.form.get('textfield', '')
    
    print("Selected Sensor", sensor)
    return jsonify({'message': f'Textfield Value: {sensor}'})  

if __name__ == '__main__':

    # Create ArgumentParser object
    parser = argparse.ArgumentParser(description="Script with two arguments")
    
     # Add arguments to the parser
    parser.add_argument("--replay_folder_path", type=str, default=r"E:\temp\example_data", help="Path argument (default: current directory)")
    
    # Parse the command line arguments
    args = parser.parse_args()
    
    # Validate and normalize the path
    UPLOAD_FOLDER = os.path.abspath(args.replay_folder_path)
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    print("replay folder path: ",UPLOAD_FOLDER)
    
    # Start the data emission in a separate thread
    print("Starting Python Webserver...")
    data_thread = threading.Thread(target=udp_receiver)
    #data_thread.daemon = True
    data_thread.start()
    
    #socketio.start_background_task(udp_receiver)
    # Start the Flask app with SocketIO support
    socketio.run(app, host='0.0.0.0',port=5000);#host = '0.0.0.0',port=5000,debug=True)

