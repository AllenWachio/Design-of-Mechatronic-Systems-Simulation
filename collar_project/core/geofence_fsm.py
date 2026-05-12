from core.base_component import SimComponent
import numpy as np

class GeofenceFSM(SimComponent):
    def setup(self, config):
        self.radius = config.geofence_radius_m
        self.hysteresis = getattr(config, 'geofence_hysteresis_m', 5.0)
        self.state = 'INSIDE'

    def reset(self):
        self.state = 'INSIDE'
        self.alerted = False
        
    def step(self, t, external_inputs):
        est_x = external_inputs.get('est_x', 0)
        est_y = external_inputs.get('est_y', 0)
        
        dist = np.sqrt(est_x**2 + est_y**2)
        beacon = 0
        
        if self.state == 'INSIDE':
            if dist > self.radius + self.hysteresis:
                self.state = 'OUTSIDE'
        elif self.state == 'OUTSIDE':
            if dist < self.radius - self.hysteresis:
                self.state = 'INSIDE'
                
        pump_enable = 1 if self.state == 'OUTSIDE' else 0
        beacon = pump_enable  # Active whenever animal is outside / pump running
        return {'pump_enable': pump_enable, 'beacon': beacon}
