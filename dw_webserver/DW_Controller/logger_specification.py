"""
Class to Store Logger Parameter
contains information and specificationuration about specified parameters
"""

class ParameterSpecification:
    
    parameter_index = None
    name = None
    expected_value = None
    required_precision = None
    
    def __init__(self,parameter_index,active,name,expected_value,required_precision):
        self.parameter_index = parameter_index
        self.active = active
        self.name = name
        self.expected_value = expected_value
        self.required_precision = required_precision
        
    def print(self):
        print("========================================")
        print("Parameter Info: ")
        print("========================================")
        print("index:               ", self.parameter_index)
        print("name:                ", self.name)
        print("expected_value:      ", self.expected_value)
        print("required_precision:  ", self.required_precision)
        print("========================================")
        
        


class LoggerSpecification:
    
    nr_of_parameters = 6 # lower, upper bound for voltage, current and pulse time
    parameters = []
    
    def __init__(self, specification):

        for parameter in specification['parameter']:
            self.parameters.append(ParameterSpecification(
                parameter['index'],
                parameter['active'],
                parameter['name'],
                parameter['expected_value'],
                parameter['required_precision'],
                
            ))
            
    def reset(self):
        self.parameters = []
        
    def setSpecification(self,specification):
         for parameter in specification['parameter']:
            self.parameters.append(ParameterSpecification(
                parameter['index'],
                parameter['active'],
                parameter['name'],
                parameter['expected_value'],
                parameter['required_precision']
            ))

            
        
        
