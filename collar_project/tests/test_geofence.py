import unittest
from core.geofence_fsm import GeofenceFSM

class DummyConfig:
    geofence_radius_m = 100

class TestGeofence(unittest.TestCase):
    def test_transitions(self):
        fsm = GeofenceFSM()
        fsm.setup(DummyConfig())
        
        # Inside
        out1 = fsm.step(0, {'est_x': 0, 'est_y': 0})
        self.assertEqual(out1['pump_enable'], 0)
        self.assertEqual(out1['beacon'], 0)
        
        # Cross to outside
        out2 = fsm.step(1, {'est_x': 101, 'est_y': 0})
        self.assertEqual(out2['pump_enable'], 1)
        self.assertEqual(out2['beacon'], 1)
        
        # Stay outside
        out3 = fsm.step(2, {'est_x': 105, 'est_y': 0})
        self.assertEqual(out3['pump_enable'], 1)
        self.assertEqual(out3['beacon'], 0) # No beacon repeated
        
        # Re-enter
        out4 = fsm.step(3, {'est_x': 99, 'est_y': 0})
        self.assertEqual(out4['pump_enable'], 0)
        self.assertEqual(out4['beacon'], 0)
        
if __name__ == "__main__":
    unittest.main()
