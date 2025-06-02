from DW_Controller.webserver import SocketApp
from DW_Model.dw_model import DWModel

class DWController:
    def __init__(self, upload_folder,model, channel_config, spec, config):
        
        self.model = model
        self.channel_config = channel_config
        self.spec = spec
        self.upload_folder = upload_folder
        
        # make an instance of the socket app
        self.socket_app = SocketApp(self.model,upload_folder,self.channel_config, self.spec, config)
        
    def run(self):
        self.socket_app.run()
        
        