import os
import json

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

class DataController():
    """
    Base class to be inherited by controllers in an MVC pattern, if database interaction via SQLAlchemy is desired.
    Contains the local database engine with all arguments, bound to a Session object.
    In the inheriting controller instance, call self.Session() to get an instance session fot database interaction.
    """
    if os.path.isfile('config/local_config.json'):
        engine = create_engine(json.load(open('config/local_config.json'))['database_string'], echo=True, echo_pool=True, pool_pre_ping=True)
    else:
        engine = create_engine(json.load(open('config/default_config.json'))['database_string'], echo=True, echo_pool=True, pool_pre_ping=True)

    Session = sessionmaker(bind=engine)
    variable_limit = 2**15 - 1  # i16 used as sqlite max variable numer