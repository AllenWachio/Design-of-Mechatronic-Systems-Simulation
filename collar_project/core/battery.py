from core.base_component import SimComponent

class Battery(SimComponent):
    def setup(self, config):
        self.C_As = (config.battery_capacity_Wh * 3600) / config.battery_nominal_voltage_V
        self.Vbatt = config.battery_nominal_voltage_V
        self.piezo_current = getattr(config, 'piezo_current_A', 0.3)
        
    @property
    def state_size(self):
        return 1 # [SOC]
        
    def reset(self):
        pass # SOC usually starts at 1
        
    def derivs(self, t, state, inputs):
        i_motor = inputs.get('motor_current', 0)
        pump_en = inputs.get('pump_enable', 0)
        i_total = max(0, i_motor) # Ignore regenerative back-EMF, only drain battery
        dsoc_dt = -i_total / self.C_As
        return [dsoc_dt]
