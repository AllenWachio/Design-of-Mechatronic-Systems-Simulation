import unittest
import numpy as np
from core.motor import Motor

class DummyConfig:
    motor_R = 0.5
    motor_L = 1e-3
    motor_Ke = 0.023
    motor_Kt = 0.023
    motor_J = 1e-5
    motor_B = 1e-6
    battery_nominal_voltage_V = 7.4

class TestMotor(unittest.TestCase):
    def test_steady_state(self):
        m = Motor()
        m.setup(DummyConfig())
        
        # Steady state speed with load=0, pump_enable=1
        # w_ss = (V * Kt) / (R*B + Ke*Kt)
        V = 7.4
        w_ss = (V * m.Kt) / (m.R * m.B + m.Ke * m.Kt)
        rpm_ss = w_ss * 60 / (2 * np.pi)
        
        self.assertGreater(rpm_ss, 2500)
        self.assertLess(rpm_ss, 3500)

if __name__ == "__main__":
    unittest.main()
