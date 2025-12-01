from unittest import main, TestCase
import secrets
from .byte_to_int import bytes_to_int
import numpy as np


class TestByteToIntFunction(TestCase):
    def setUp(self)->None:
        pass

    def test_random_input(self):
        
        random_bytes = secrets.token_bytes(2)
        
        print(bytes_to_int(random_bytes, 0))
        print(int.from_bytes(random_bytes, 'little', signed=True))
        
        np.testing.assert_equal(bytes_to_int(random_bytes, 0), int.from_bytes(random_bytes, 'little', signed=True))
        

        