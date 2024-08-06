from DW_Model.dw_model import DWModel
from DW_Controller.controller import DWController
import toml

if __name__ == '__main__':
    # load configuration
    with open("config_orbital.toml", 'r') as f:
        config = toml.load(f)
        
    upload_folder = r'C:\Daten\DigitalWolfram\DataStorage\Orbital_Messungen_1806'
    
    # create model
    model = DWModel(config)
    
    #create controller
    controller = DWController(upload_folder,model,config)
    
    # run the controller
    controller.run()