from DW_Controller.webserver import SocketApp
from DW_Model.dw_model import DWModel

class DWController:
    def __init__(self, upload_folder,model, config):
        
        self.model = model
        self.config = config
        self.upload_folder = upload_folder
        
        # make an instance of the socket app
        self.socket_app = SocketApp(self.model,upload_folder,self.config)
        
    def run(self):
        self.socket_app.run()
        
        