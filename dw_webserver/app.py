
import eventlet
eventlet.monkey_patch()

import json
import os.path
import shutil

from DW_Model.dw_session_controller import DWSessionController
from DW_Controller.controller import DWController
import toml

if __name__ == '__main__':
    if not os.path.isfile('config/local_config.json'):
        shutil.copy('config/default_config.json', 'config/local_config.json')

    with open('config/local_config.json') as local_configuration:
        config_data = json.load(local_configuration)
        channel_config = config_data['channel_configuration']
        specification = config_data['specification']
        upload_folder = config_data['upload_folder']
        technical_config = config_data['technical_configuration']

    # load configuration
    with open(channel_config, 'r') as f:
        config = toml.load(f)

    with open(specification, 'r') as f:
        spec = toml.load(f)

    with open(technical_config, 'r') as f:
        tech = toml.load(f)

    # create model
    model = DWSessionController(config, spec, tech)
    
    #create controller
    controller = DWController(upload_folder,model,config,spec)
    
    # run the controller
    controller.run()
