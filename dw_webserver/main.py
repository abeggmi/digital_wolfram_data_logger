import numpy as np
from live_mode import LiveThread
from replay_mode import ReplayThread
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import time

app = Flask(__name__)
socketio = SocketIO(app)

if __name__ == "__main__":
    liveThread = LiveThread(socketio)

    
    liveThread.start()

    liveThread.startMeasurement()

    
    print("thread created")
    time.sleep(0.5)
    liveThread.stopMeasurement()

    
    liveThread.join()

    
    time.sleep(1)
    
    print("restart")
    
    liveThread = LiveThread(socketio)
    liveThread.start()

    liveThread.startMeasurement()

    
    print("thread created")
    time.sleep(0.5)
    liveThread.stopMeasurement()

    
    liveThread.join()

    