import unittest
import json
import os
import toml
import sys
import numpy as np
from deepdiff import DeepDiff  # Import DeepDiff for efficient comparison

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from DW_Controller.load_data import load_data
from DW_Controller.logger_config import LoggerConfig
from dw_webserver.DW_Model.dw_session_controller import DWSessionController

class TestNonOrbitalMode(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Define relative paths for config and test data
        cls.config_path = os.path.join(os.path.dirname(__file__), '../config/config.toml')
        cls.file_path = os.path.join(os.path.dirname(__file__), 'Test_Reference/nonOribtal/241011150048_111024_03_04.bin')
        cls.reference_file_1run = os.path.join(os.path.dirname(__file__), 'Test_Reference/nonOribtal/orbital_100s_puls_turb_1run.json')
        cls.reference_file_2run = os.path.join(os.path.dirname(__file__), 'Test_Reference/nonOribtal/orbital_100s_puls_turb_2run.json')

        # Load configuration and data
        cls.channel_data_container, _ = load_data(cls.file_path)
        with open(cls.config_path, 'r') as f:
            cls.config = toml.load(f)

        # Initialize logger configuration
        cls.loggerConfig = LoggerConfig(cls.config)

    def setUp(self):
        # Create a fresh DWSessionController instance for each test
        self.model = DWSessionController(config={}, specification={})
        self.model.setMode(0)

    def run_test(self, number_of_repeats, reference_file):
        generated_output = []
        
        # Prepare scaled data from channels
        ch = self.loggerConfig.channels[2]
        voltage_data = np.float32(self.channel_data_container.channels[2].data) * ch.scale + ch.offset
        ch = self.loggerConfig.channels[3]
        current_data = np.abs(np.float32(self.channel_data_container.channels[3].data) * ch.scale + ch.offset)
        ch = self.loggerConfig.channels[4]
        toothrack_data = np.abs(np.float32(self.channel_data_container.channels[4].data))
        ch = self.loggerConfig.channels[7]
        z_axis_data = np.abs(np.float32(self.channel_data_container.channels[7].data) * ch.scale - ch.offset)

        nr_of_chunks = len(current_data) // 1000

        # Run the model analysis multiple times as specified by number_of_repeats
        for iteration_num in range(number_of_repeats):
            for i in range(nr_of_chunks):
                condition_dict = self.model.evaluateData(
                    voltage_data[i*1000:(i+1)*1000],
                    current_data[i*1000:(i+1)*1000],
                    toothrack_data[i*10:(i+1)*10],
                    z_axis_data[i*10:(i+1)*10]
                )

                # Structure condition_dict as per the reference format
                structured_dict = {
                    "Arc_start": {
                        "ASA": condition_dict["ASA"],
                        "AON": condition_dict["AON"],
                        "ASM": condition_dict["ASM"],
                        "AST": condition_dict["AST"],
                        "ASF": condition_dict["ASF"],
                        "ASQ": condition_dict["ASQ"]
                    },
                    "Arc_stability": {
                        "ASL": condition_dict["ASL"],
                        "AUA": condition_dict["AUA"]
                    },
                    "Gas_coverage": {
                        #"GCI": condition_dict["GCI"],
                        "TUR": condition_dict["TUR"],
                        "GFR": condition_dict["GFR"]
                    },
                    "Weld_mode": {
                        "IMO": condition_dict["IMO"],
                        "POL": condition_dict["POL"]
                    },
                    "Weld_stats": {
                        "PV1": condition_dict["PV1"],
                        "PV2": condition_dict["PV2"],
                        "PI1": condition_dict["PI1"],
                        "PI2": condition_dict["PI2"],
                        "PT1": condition_dict["PT1"],
                        "PT2": condition_dict["PT2"]
                    }
                }

                generated_output.append(structured_dict)

            # Reset model at the end of each repeat
            self.model.reset()

        # Load reference output
        with open(reference_file, 'r') as file:
            reference_output = json.load(file)

        # Remove 'GCI' from generated_output
        for item in generated_output:
            if 'Gas_coverage' in item and 'GCI' in item['Gas_coverage']:
                del item['Gas_coverage']['GCI']

        # Remove 'GCI' from reference_output
        for item in reference_output:
            if 'Gas_coverage' in item and 'GCI' in item['Gas_coverage']:
                del item['Gas_coverage']['GCI']

        # Compare generated output to reference output using DeepDiff
        diff = DeepDiff(
            generated_output, 
            reference_output, 
            significant_digits=3,  # Compare floats up to 3 significant digits
        )

        # If differences exist, fail the test and print details
        if diff:
            print("Differences Detected:")
            for key, value in diff.items():
                print(f"\nKey: {key}")
                for detail in value:
                    print(f" - {detail}")
            self.fail("The generated output does not match the reference.")

    #### GCI currently excluded!!!!!!

    def test_nonOrbital_1run(self):
        self.run_test(number_of_repeats=1, reference_file=self.reference_file_1run)
    
    def test_nonOrbital_2run(self):
        self.run_test(number_of_repeats=2, reference_file=self.reference_file_2run)

if __name__ == "__main__":
    unittest.main()
