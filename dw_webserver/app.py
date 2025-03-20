
import eventlet
import json
eventlet.monkey_patch()

from DW_Model.dw_model import DWModel
from DW_Controller.controller import DWController
import toml

if __name__ == '__main__':
    with open('local_config.json') as local_configuration:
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
    
    # run the controller
    controller.run()
