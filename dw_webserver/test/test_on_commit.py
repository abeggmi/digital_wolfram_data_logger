import pytest
import threading
import json
import toml

import socket
import socketio
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit

import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from DW_Model.dw_model import DWModel
from DW_Controller.controller import DWController

"""
On Commit, assert that the application can still open normally. Further, check that the weberver sends the correct signals
"""


@pytest.fixture(scope="module")
def setup_webserver():
    with open('config/local_config.json') as local_configuration:
        config_data = json.load(local_configuration)
        channel_config = config_data['channel_configuration']
        specification = config_data['specification']
        upload_folder = config_data['upload_folder']

    # load configuration
    with open(channel_config, 'r') as f:
        config = toml.load(f)

    with open(specification, 'r') as f:
        spec = toml.load(f)

    # create model
    model = DWModel(config, spec)
    
    #create controller
    controller = DWController(upload_folder,model,config,spec)
    webserver_thread = threading.Thread(target=controller.run)
    webserver_thread.daemon = True
    webserver_thread.start()

    return [controller, model]

@pytest.fixture(scope="module")
def mock_driver_socket():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('127.0.0.1', 8585))

    return sock

def socket_wait_for_udp(socket: socket, result: list):
    data, adress = socket.recvfrom(1024)
    result.append(data)
    return

# TODO: rewrite socket to use namespaces and emit instead of routes for connection, then enable mock client with functioning namespaces.
# @pytest.fixture(scope="session")
# def mock_client_socket():
#     sio = socketio.Client()
#     sio.connect("http://localhost:5000", transports=['polling'], namespaces=['/'])

#     return sio

def test_setup(setup_webserver):
    try:
        controller, model = setup_webserver
        assert 1
    except Exception as e:
        print(repr(e))
        assert 0

def test_stop_live_measurement(setup_webserver, mock_driver_socket):
    expected_result = bytearray(b'\x00'*32)
    expected_result[:4]=b'STOP'

    controller, model = setup_webserver
    dio = mock_driver_socket

    result = []
    driver_thread = threading.Thread(target=socket_wait_for_udp, args=[dio, result])
    driver_thread.start()

    controller.socket_app.stop_live_measurement()
    driver_thread.join()
    assert result[0] == expected_result
        
