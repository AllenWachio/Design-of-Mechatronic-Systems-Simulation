from core.base_component import SimComponent
import numpy as np

class Motor(SimComponent):
    def setup(self, config):
        self.R = config.motor_R
        self.L = config.motor_L
        self.Ke = config.motor_Ke
        self.Kt = config.motor_Kt
        self.J = config.motor_J
        self.B = config.motor_B
        self.Vbatt = config.battery_nominal_voltage_V
        
    @property
    def state_size(self):
        return 2  # [i, w]
        
    def derivs(self, t, state, inputs):
        i, w = state
        pump_enable = inputs.get('pump_enable', 0)
        T_load = inputs.get('T_load', 0)
        
        V = self.Vbatt * pump_enable
        
        di_dt = (V - self.R * i - self.Ke * w) / self.L
        dw_dt = (self.Kt * i - self.B * w - T_load) / self.J
        
        return [di_dt, dw_dt]
