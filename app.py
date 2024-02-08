from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import random
import threading
import time
import numpy as np
import socket
import struct

app = Flask(__name__)
socketio = SocketIO(app)

system_status = 0

nr_of_datapoints = 500


data = np.zeros(nr_of_datapoints*2)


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
        
                
# Route for the main web page1    start = time.time()

@app.route('/')
def index():
    return render_template('index.html')

# SocketIO event handler
@socketio.on('connect', namespace='/test')
def handle_connect():
    print('Client connected')
    emit('update_data', {'data': 0})  # Initial data on connection
    
@app.route('/plot')
def plot():
    return render_template('plot.html')

@app.route('/settings')
def settings():
    return render_template('settings.html')
 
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


if __name__ == '__main__':
    # Start the data emission in a separate thread
    data_thread = threading.Thread(target=udp_receiver)
    #data_thread.daemon = True
    data_thread.start()
    
    #socketio.start_background_task(udp_receiver)
    # Start the Flask app with SocketIO support
    socketio.run(app, host='0.0.0.0',port=5000);#host = '0.0.0.0',port=5000,debug=True)

