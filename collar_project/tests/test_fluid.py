import unittest
import numpy as np
from core.fluid_loop import FluidLoop

class DummyConfig:
    fluid_Cf = 5e-11
    pump_displacement_m3_per_rev = 1e-6
    pump_volumetric_efficiency = 0.8
    check_valve_cracking_pressure_Pa = 1000
    fluid_Cd = 0.6
    orifice_area_m2 = 1e-6
    fluid_density = 1000
    eta_mech = 0.9
    pressure_sensor_noise_std_Pa = 0
    flow_sensor_noise_std_m3s = 0

class TestFluid(unittest.TestCase):
    def test_valve_crack_and_orifice(self):
        fluid = FluidLoop()
        fluid.setup(DummyConfig())
        
        # Pressure below crack
        out1 = fluid.step(0, {'fluid_P': 500, 'motor_w': 314})
        self.assertEqual(out1['Q_valve'], 0)
        
        # Pressure above crack
        P = 2000
        out2 = fluid.step(1, {'fluid_P': P, 'motor_w': 314})
        Q_expected = fluid.Cd * fluid.Aorifice * np.sqrt(2 * P / fluid.rho)
        self.assertAlmostEqual(out2['Q_valve'], Q_expected)

if __name__ == "__main__":
    unittest.main()
