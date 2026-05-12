from abc import ABC, abstractmethod

class SimComponent(ABC):
    def setup(self, config):
        pass
        
    def reset(self):
        pass
        
    def step(self, t, external_inputs):
        return {}
        
    def derivs(self, t, state, inputs):
        return []
        
    @property
    def state_size(self):
        return 0
