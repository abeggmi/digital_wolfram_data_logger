
import eventlet
eventlet.monkey_patch()

from DW_Model.dw_model import DWModel
from DW_Controller.controller import DWController
import toml

if __name__ == '__main__':
    # load configuration
    with open("config.toml", 'r') as f:
        config = toml.load(f)

    with open("specification.toml", 'r') as f:
        spec = toml.load(f)
        
    upload_folder = r'C:/Users/with/Documents/DigitalWolfram/Test Data'
    
    # create model
    model = DWModel(config, spec)
    
    #create controller
    controller = DWController(upload_folder,model,config,spec)
    
    # run the controller
    controller.run()