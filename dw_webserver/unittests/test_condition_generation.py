
import sys
import os
import math

import toml
import json

import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from DW_Controller.load_data import ChannelDataContainer
from DW_Controller.logger_config import LoggerConfig
from DW_Model.dw_session_controller import DWSessionController

if __name__ == '__main__':
    file_name = "250526195702_M3.1-DWF.bin"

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

    file_path = upload_folder + file_name
    ref_file = "./test/Test_Reference/" + file_name.replace('.bin', '.csv')

    # load data
    with open(file_path,"rb") as file:
        data = file.read()
    num_bytes = len(data)

    # create model
    model = DWSessionController(config, spec, tech)
    loggerConfig = LoggerConfig(config)
    
    channel_data = ChannelDataContainer(30)
    channel_data.runParsing(data, num_bytes)
    
    for ch in loggerConfig.channels:
        channel_data.channels[ch.channel_index].scaleChannel(ch.scale,ch.offset)
    
    nr_of_chunks = len(channel_data.channels[2].data)//1000

    df_ref = pd.read_csv(ref_file)
    test_passed = True
    for i in range(nr_of_chunks):
        condition = model.evaluateData(channel_data.channels[2].data[i*1000:i*1000+1000],channel_data.channels[3].data[i*1000:i*1000+1000],channel_data.channels[4].data[i*10:i*10+10],channel_data.channels[7].data[i*10:i*10+10])
        for k, v in condition.items():
            if k != 'PFR':
                reference_value = df_ref[k][i]
                if not math.isclose(reference_value, v, abs_tol=1e-6):
                    test_passed = False
                    print(f"Difference of condition {k} at chunk {i}: expected {reference_value}, actual {v}")

    if test_passed:
        print("Test passed - Same values as in reference file")
    else:
        print("Test failed")