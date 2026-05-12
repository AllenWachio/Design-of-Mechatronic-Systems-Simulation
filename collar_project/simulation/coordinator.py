import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../embedded_control')))
from embedded_logic import CollarController

import numpy as np
from core.gps_sensor import GPSSensor
from core.motor import Motor

from core.fluid_loop import FluidLoop
from core.battery import Battery
from simulation.logger import SimLogger

class Coordinator:
    def __init__(self, config):
        self.config = config
        self.gps = GPSSensor()
        # Use the isolated embedded micro-controller logic!
        self.fsm = CollarController()
        # Ensure embedded logic syncs with the desktop simulation physics config
        import embedded_logic
        embedded_logic.RADIUS_M = config.geofence_radius_m

        self.motor = Motor()
        self.fluid = FluidLoop()
        self.battery = Battery()
        
        self.components = [self.gps, self.motor, self.fluid, self.battery]
        for c in self.components:
            c.setup(config)
            
        self.logger = SimLogger()
        self.dt = config.simulation_time_step_s
        self.Tsim = config.simulation_duration_s
        
        # State: [motor_i, motor_w, fluid_P, V_res, SOC]
        res_cap = getattr(self.config, 'reservoir_capacity_m3', 0.0005)
        self.state = np.array([0.0, 0.0, 0.0, res_cap, 1.0])
        self.t = 0.0
        
    def step_interactive(self, target_x, target_y):
        true_x, true_y = target_x, target_y
        
        # Discrete steps
        gps_out = self.gps.step(self.t, {'true_x': true_x, 'true_y': true_y})
        
        # Hardware-in-the-Loop: Evaluate the embedded logic!
        mock_v_batt = 4.2 * self.state[4] # Approximate Volts = Max * SOC%
        self.fsm.loop(gps_out['est_x'], gps_out['est_y'], mock_v_batt, self.dt * 1000.0)
        
        # Extract the Digital IO output pins into the numerical physics simulator
        fsm_out = {
            'pump_enable': 1 if self.fsm.pump_pin else 0,
            'beacon': 1 if self.fsm.beacon_pin else 0
        }
        
        fluid_out = self.fluid.step(self.t, {'fluid_P': self.state[2], 'V_res': self.state[3], 'motor_w': self.state[1], 'pump_enable': fsm_out['pump_enable']})
        
        self.logger.log(self.t, 
                        x_true=true_x, y_true=true_y,
                        x_est=gps_out['est_x'], y_est=gps_out['est_y'],
                        pump_enable=fsm_out['pump_enable'],
                        beacon=fsm_out['beacon'],
                        motor_i=self.state[0], motor_w=self.state[1],
                        fluid_P=self.state[2], P_sens=fluid_out['P_sens'],
                        Q_valve=fluid_out['Q_valve'], Q_sens=fluid_out['Q_sens'],
                        V_res=self.state[3], soc=self.state[4], T_load=fluid_out['T_load'])
        
        inputs = {
            'pump_enable': fsm_out['pump_enable'],
            'T_load': fluid_out['T_load'],
            'motor_w': self.state[1],
            'motor_current': self.state[0]
        }
        
        mot_d = self.motor.derivs(self.t, self.state[0:2], inputs)
        fluid_d = self.fluid.derivs(self.t, self.state[2:4], inputs)
        batt_d = self.battery.derivs(self.t, [self.state[4]], inputs)
        
        d_state = np.array(mot_d + fluid_d + batt_d)
        self.state = self.state + d_state * self.dt
        self.state[3] = max(0.0, self.state[3]) # clamp V_res
        
        self.t += self.dt
        return self.logger.get_data()
        
    def get_true_trajectory(self, t):
        x = 90 + 1.0 * t  # Starts at 90m, moves out 1m/s
        y = 0.0
        return x, y
        
    def run(self):
        while self.t <= self.Tsim:
            x, y = self.get_true_trajectory(self.t)
            self.step_interactive(x, y)
        return self.logger.get_data()
