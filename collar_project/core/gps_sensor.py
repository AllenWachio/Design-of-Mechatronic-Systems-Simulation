import numpy as np
from core.base_component import SimComponent

class GPSSensor(SimComponent):
    def setup(self, config):
        self.noise_std = config.gps_noise_std_m
        self.update_interval = 1.0 / config.gps_update_rate_Hz
        self.last_update_time = -np.inf
        self.last_x = 0.0
        self.last_y = 0.0
        
    def step(self, t, external_inputs):
        true_x, true_y = external_inputs.get('true_x', 0), external_inputs.get('true_y', 0)
        
        if t - self.last_update_time >= self.update_interval - 1e-6:
            self.last_x = true_x + np.random.normal(0, self.noise_std)
            self.last_y = true_y + np.random.normal(0, self.noise_std)
            self.last_update_time = t
            
        return {'est_x': self.last_x, 'est_y': self.last_y}
