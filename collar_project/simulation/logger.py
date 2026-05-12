class SimLogger:
    def __init__(self):
        self.data = {}
        
    def log(self, t, **kwargs):
        if 't' not in self.data:
            self.data['t'] = []
        self.data['t'].append(t)
        
        for k, v in kwargs.items():
            if k not in self.data:
                self.data[k] = []
            self.data[k].append(v)
            
    def get_data(self):
        return self.data
