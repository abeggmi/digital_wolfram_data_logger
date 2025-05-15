from DW_Controller.webserver import SocketApp
from DW_Model.dw_model import DWModel

class DWController:
    def __init__(self, upload_folder,model, config, spec, database_uri):
        
        self.model = model
        self.config = config
        self.spec = spec
        self.upload_folder = upload_folder
        
        # make an instance of the socket app
        self.socket_app = SocketApp(self.model,upload_folder,self.config, self.spec, database_uri)
        
    def run(self):
        self.socket_app.run()
        
        