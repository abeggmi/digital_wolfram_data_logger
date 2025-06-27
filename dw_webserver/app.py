
import eventlet
eventlet.monkey_patch()

import json
import os.path
import shutil
from sqlalchemy import inspect
from DW_Model.dw_model import DWModel
from DW_Controller.controller import DWController
from DW_Controller.database.base import Base
from DW_Controller.database.data_controller import DataController
import toml

def is_database_empty(engine):
    """Check if the database has tables."""
    inspector = inspect(engine)
    return not inspector.get_table_names()

if __name__ == '__main__':
    if not os.path.isfile('config/local_config.json'):
        shutil.copy('config/default_config.json', 'config/local_config.json')

    with open('config/local_config.json') as local_configuration:
        config_data = json.load(local_configuration)
        channel_config = config_data['channel_configuration']
        specification = config_data['specification']
        upload_folder = config_data['upload_folder']
        technical_config = config_data['technical_configuration']

    if is_database_empty(DataController.engine):
        Base.metadata.create_all(DataController.engine)

    # load configuration
    with open(channel_config, 'r') as f:
        channel_config = toml.load(f)

    with open(specification, 'r') as f:
        spec = toml.load(f)

    with open(technical_config, 'r') as f:
        tech = toml.load(f)

    # create model
    model = DWModel(channel_config, spec, tech)
    
    #create controller
    controller = DWController(upload_folder,model,channel_config,spec,config_data)
    
    # run the controller
    controller.run()
