import json

class Config:
    def __init__(self, filename=None):
        if filename is None:
            filename = __import__('os').path.join(__import__('os').path.dirname(__file__), "config.json")
        with open(filename, 'r') as f:
            data = json.load(f)
        for key, value in data.items():
            setattr(self, key, value)
            
    def update(self, override_dict):
        for key, value in override_dict.items():
            setattr(self, key, value)
