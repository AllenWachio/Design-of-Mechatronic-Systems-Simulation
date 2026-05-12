from core.base_component import SimComponent
import numpy as np

class FluidLoop(SimComponent):
    def setup(self, config):
        self.Cf = config.fluid_Cf
        self.D_pump = getattr(config, 'pump_displacement_m3_per_rev', 1e-6)
        self.eta_v = getattr(config, 'pump_volumetric_efficiency', 0.8)
        self.Pcrack = getattr(config, 'check_valve_cracking_pressure_Pa', 1000)
        self.Cd = getattr(config, 'fluid_Cd', 0.6)
        self.Aorifice = getattr(config, 'orifice_area_m2', 5e-6)
        self.rho = getattr(config, 'fluid_density', 1000)
        self.eta_mech = getattr(config, 'eta_mech', 0.9)
        
        self.sigma_P = getattr(config, 'pressure_sensor_noise_std_Pa', 10.0)
        self.sigma_Q = getattr(config, 'flow_sensor_noise_std_m3s', 1e-9)
        
        self.Q_piezo_nom = getattr(config, 'piezo_flow_rate_m3s', 1.5e-6)
        self.V_int_max = getattr(config, 'chamber_capacity_m3', 10e-6)
        
    @property
    def state_size(self):
        return 2 # [P, V_res]
        
    def derivs(self, t, state, inputs):
        P, V_res = state
        w = inputs.get('motor_w', 0)
        
        Q_pump = self.eta_v * self.D_pump * w / (2 * np.pi)
        if V_res <= 0 and Q_pump > 0:
            Q_pump = 0
            
        if P < self.Pcrack:
            Q_valve = 0
        else:
            Q_valve = self.Cd * self.Aorifice * np.sqrt(2 * max(P, 0) / self.rho)
            
        dP_dt = (Q_pump - Q_valve) / self.Cf
        
        # When reservoir is empty, system sucks air, causing rapid pressure loss
        if V_res <= 0 and P > 0:
            dP_dt -= P * 100.0
        # Prevent pressure from getting indefinitely stuck at Pcrack when pump is off
        elif Q_pump == 0 and P > 0:
            dP_dt -= (P / self.Cf) * 1e-10
            
        dV_res_dt = -Q_pump
        
        return [dP_dt, dV_res_dt]
        
    def step(self, t, external_inputs):
        P = external_inputs.get('fluid_P', 0)
        V_res = external_inputs.get('V_res', 0)
        w = external_inputs.get('motor_w', 0)
        
        Q_pump = self.eta_v * self.D_pump * w / (2 * np.pi)
        if V_res <= 0: Q_pump = 0
            
        if P < self.Pcrack:
            Q_valve = 0
        else:
            Q_valve = self.Cd * self.Aorifice * np.sqrt(2 * max(P, 0) / self.rho)
            
        P_sens = P + np.random.normal(0, self.sigma_P)
        Q_sens = Q_valve + np.random.normal(0, self.sigma_Q)
        
        T_load = self.D_pump * P / (2 * np.pi * self.eta_mech)
        if V_res <= 0:
            T_load = 0
        
        return {'P_sens': P_sens, 'Q_sens': Q_sens, 'Q_valve': Q_valve, 'T_load': T_load}
