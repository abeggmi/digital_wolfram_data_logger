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
from load_data import load_data
import os


app = Flask(__name__)
socketio = SocketIO(app)

# Parameters
nr_of_datapoints = 500

# Parameters and Variables for Replay Mode
UPLOAD_FOLDER = '/home/isc/temp'  # Set the fixed path on the server
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

voltage_data = None
current_data = None
emit_index = 0;
replay_running=0;
replay_thread_running = 0;
replay_speed = 0.25;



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

# SocketIO event handler
@socketio.on('connect', namespace='/test')
def handle_connect():
    print('Client connected')
    emit('update_data', {'data': 0})  # Initial data on connection
    
#======================================================================
# Live View
#======================================================================

def udp_receiver():
    
    UDP_IP = "127.0.0.1"
    UDP_PORT = 5006
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.bind((UDP_IP,UDP_PORT))
   
    print("hello from receiver")
    ARRAY_SIZE = 1000
    i = 0;
    start = time.time()
    
    while True:
        
        data,addr = sock.recvfrom(ARRAY_SIZE*4);
        float_array = struct.unpack(f'{ARRAY_SIZE}f',data)
      
        
        socketio.emit('update_data', {'data': list(float_array)}, namespace='/test')
        
        if (i==100):
            i= 0;
            print("voltage data: ")
            print(float_array[0:10])
            print("voltage data: ")
            print(float_array[500:510])
            #print("time: ", time.time()-start)
        else:
            i+=1;
 
@app.route('/btn_start_click', methods=['POST'])
def button_start_click():
    textfield_value = request.form.get('textfield', '')
    print("measurement Name", textfield_value)
    # send start to C Programm
    print('Button Start Clicked! State:')  
    
    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:5]=b'start'
    message_buffer[5:]=textfield_value.encode()
    print(message_buffer)
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))

    sock.close()
        
    return jsonify({'message': 'Button Start Clicked!'})


@app.route('/btn_stop_click', methods=['POST'])
def button_stop_click():
    # send stop to C Programm
    
    print('Button Stop Clicked! State:')  
    
    UDP_IP = "127.0.0.1"
    UDP_PORT = 8585
    message_buffer = bytearray(b'\x00'*32)
    message_buffer[:4]=b'stop'
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    sock.sendto(message_buffer,(UDP_IP,UDP_PORT))
    sock.close()
        
    return jsonify({'message': 'Button Stop Clicked!'})

@app.route('/btn_auto_trig_click', methods=['POST'])
def button_auto_trig_click():
    # send stop to C Programm
    textfield_value = request.form.get('textfield', '')
    print("measurement Name", textfield_value)
    
    print('Button Auto Trig Stop Clicked! State:')  
    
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
    return [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))]


# emit file routine for replay mode
def emit_file_data():
    print("hello from replay thread")
    global emit_index
    global replay_running
    global replay_speed
    nr_of_pakets = len(voltage_data)//nr_of_datapoints
    print(nr_of_pakets)
    data = np.zeros(2*nr_of_datapoints)
    
    print(replay_thread_running)
    print(replay_running)
    
    
    while(replay_thread_running==1):
        print("while 1")

        while(replay_running==1 and emit_index<nr_of_pakets):
            print("emit data")
            data[0:nr_of_datapoints]= voltage_data[emit_index*nr_of_datapoints:emit_index*nr_of_datapoints+nr_of_datapoints];
            data[nr_of_datapoints:2*nr_of_datapoints]=current_data[emit_index*nr_of_datapoints:emit_index*nr_of_datapoints+nr_of_datapoints];
            socketio.emit('update_data_replay', {'data': data.tolist()}, namespace='/test')
            time.sleep(0.05*1/replay_speed)  # Adjust the sleep time based on your desired update rate
            
            emit_index+=1
            
        time.sleep(0.5)
            
        
            
    emit_index=0;
        
    print("bye from emit file data thread");

# Get the list of available files
@app.route('/get_files', methods=['GET'])
def get_files():
    print("hello from get files")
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
        print('Button Replay Start Clicked! State:')
    elif (replay_running==1):
        replay_running =0;
        print('Button Replay Pause Clicked! State:')
    
    return jsonify({'message': 'Button Replay Start/Pause Clicked!'})

# Replay Clear Button
@app.route('/btn_replay_clear_click', methods=['POST'])
def button_replay_clear_click():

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
    global voltage_data,current_data
    global replay_running
    global replay_thread_running
    
    # if replay is running stop replay
    if (replay_thread_running==1):
        replay_thread_running= 0;
        print("replay stopped")
        time.sleep(0.5)
        
    # get the file name
    textfield_value = request.form.get('textfield', '')
    
    file_path = os.path.join(UPLOAD_FOLDER, textfield_value);
    print(file_path)
    
    voltage_data=None
    current_data=None
    dusk = time.time()
    voltage_data, current_data, legal_data = load_data(file_path)
    dawn = time.time()
    print("time to load file: ", dawn-dusk)
    
    # notify legality of data
    if legal_data:
        status = "Data is legal"
    else:
        status = "Data is not legal"

    socketio.emit('update_status', {'data': legal_data}, namespace='/test')
    
    # start replay thread
    print("start replay thread")
    replay_thread_running=1;
    dusk = time.time()
    data_thread = threading.Thread(target=emit_file_data)
    data_thread.daemon = True
    data_thread.start()
    dawn = time.time()
    print("time to start replay thread: ", dawn-dusk)
    
    
    print("measurement Name", textfield_value)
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


if __name__ == '__main__':
    # Start the data emission in a separate thread
    data_thread = threading.Thread(target=udp_receiver)
    #data_thread.daemon = True
    data_thread.start()
    
    #socketio.start_background_task(udp_receiver)
    # Start the Flask app with SocketIO support
    socketio.run(app, host='0.0.0.0',port=5000);#host = '0.0.0.0',port=5000,debug=True)

