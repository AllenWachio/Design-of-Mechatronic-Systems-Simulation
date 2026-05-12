import math

# =============================================================================
# --- CONFIGURATION CONSTANTS ---
# =============================================================================
RADIUS_M = 100.0            # Geofence boundary
HYSTERESIS_M = 5.0          # Inner hysteresis ring to prevent rapid toggling
BEACON_PULSE_MS = 100       # Duration of the beacon signal pulse
BATTERY_CUTOFF_V = 3.2      # Low-voltage threshold to disable the pump
LOG_INTERVAL_MS = 1000      # Structured log output frequency

# =============================================================================
# --- STATE DEFINITIONS ---
# =============================================================================
STATE_INSIDE = "INSIDE"
STATE_OUTSIDE = "OUTSIDE"

class CollarController:
    """
    Hardware-in-the-loop logic companion.
    Designed to be easily ported to MicroPython/CircuitPython or a C++ Arduino loop.
    Employs single-threaded, non-blocking evaluation logic.
    """
    def __init__(self):
        # Hardware Output Target States
        self.pump_pin = False
        self.beacon_pin = False
        
        # Internal Logic State
        self.state = STATE_INSIDE
        self.beacon_start_time = 0
        self.last_log_time = 0
        
        # Sensor Registers
        self.current_x = 0.0
        self.current_y = 0.0
        self.battery_v = 4.2

        # Virtual clock for hardware simulation
        self.sim_time_ms = 0
        
        # Analytics tracking for tests
        self.total_beacon_pulses = 0

    def get_time_ms(self):
        """Returns the current milliseconds (Mocks Arduino's millis() / Python's time.ticks_ms())"""
        return self.sim_time_ms
        
    def read_sensors(self, mock_x, mock_y, mock_v):
        """Mocks reading from physical ADCs, UART GPS chips, etc."""
        self.current_x = mock_x
        self.current_y = mock_y
        self.battery_v = mock_v
        
    def loop(self, mock_x, mock_y, mock_v, dt_ms):
        """
        The main embedded executing loop. Must be called rapidly and constantly.
        Non-blocking implementation.
        """
        self.sim_time_ms += dt_ms
        
        # 1. Update Hardware Registers
        self.read_sensors(mock_x, mock_y, mock_v)
        now = self.get_time_ms()
        
        # 2. Compute Physical Metrics
        distance = math.sqrt(self.current_x**2 + self.current_y**2)
        
        # 3. Handle Hardware Safety Interlocks (Low Battery)
        pump_safety_enabled = True
        if self.battery_v < BATTERY_CUTOFF_V:
            pump_safety_enabled = False

        # 4. Geofence State Machine
        if self.state == STATE_INSIDE:
            if distance > RADIUS_M:
                self.state = STATE_OUTSIDE
                self.beacon_start_time = now
                self.beacon_pin = True
                self.total_beacon_pulses += 1
                
        elif self.state == STATE_OUTSIDE:
            if distance < (RADIUS_M - HYSTERESIS_M):
                self.state = STATE_INSIDE
                # Note: Returning inside does NOT fire the beacon, only exiting does.
                
        # 5. Output Management - Pump
        if pump_safety_enabled and self.state == STATE_OUTSIDE:
            self.pump_pin = True
        else:
            self.pump_pin = False
            
        # 6. Output Management - Non-Blocking Beacon Timer
        if self.beacon_pin and (now - self.beacon_start_time >= BEACON_PULSE_MS):
            self.beacon_pin = False
            
        # 7. Output Management - Telemetry/Logging
        if now - self.last_log_time >= LOG_INTERVAL_MS:
            self.last_log_time = now
            self.log_status(distance)

    def log_status(self, distance):
        """Outputs telemetry payload over UART/Serial Terminal"""
        pump_str = "ON" if self.pump_pin else "OFF"
        print(f"Time(s): {self.get_time_ms()/1000.0:05.1f} | X: {self.current_x:+06.1f} | Y: {self.current_y:+06.1f} | "
              f"Distance(m): {distance:05.1f} | State: {self.state:7} | Pump: {pump_str:3} | Battery_V: {self.battery_v:.2f}")

