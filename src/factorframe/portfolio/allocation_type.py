from enum import Enum

class AllocationType(Enum):
    INDEXING=("index",["date"])
    PICKING=("pick", ["date","group"])
    
    def __init__(self,name_string,columns):
        self.name_string = name_string
        self.columns = columns