# Embedded Control-Logic Companion

This folder contains a simplified, real-time hardware simulation companion tailored for embedded platforms. It separates the digital logic from the computationally heavy Python numerical physics simulation to allow Hardware-in-the-Loop (HIL) testing of the control logic.

## Rationale for the Chosen Platform

Instead of requiring an Arduino C++ compiler (`.ino`) and a bulky hardware emulator like Wokwi, this prototype is written in pure Python mimicking exact embedded control patterns (`setup()` and `loop()`).

- **Portability to MicroPython/CircuitPython**: The `embedded_logic.py` structure translates 1-to-1 to MicroPython running on real microcontrollers like the ESP32 or Raspberry Pi Pico.
- **Ease of Desktop Testing**: You do not need to install cross-compilers. You can run the entire test suite immediately in any terminal.
- **Component Abstraction**: Hardware properties (reading an ADC pin, writing a GPIO pin) are abstracted behind function calls (`self.pump_pin = True`, `self.read_sensors()`), meaning moving to a physical board only requires swapping out these 2-3 lines with their hardware equivalents (e.g. `machine.Pin(2, machine.Pin.OUT).value(1)`).

## Simulated Wiring Diagram (For transitioning to real hardware)

If building a physical test-bench for this logic, map the inputs/outputs as follows:

- **Inputs**:
  - `current_x` / `current_y`: A GPS module (e.g., NEO-6M) communicating over UART (TX/RX pins).
  - `battery_v`: A voltage divider circuit connected to an Analog-to-Digital Converter (ADC) input pin (e.g., A0).
- **Outputs**:
  - `pump_pin`: Connected to a MOSFET or Relay gate driving the fluid pump (e.g., Digital Pin 5).
  - `beacon_pin`: Connected to an external RF transmitter module or indicator LED (e.g., Digital Pin 6).

## Step-by-Step Usage Instructions

1. **Open a terminal** and navigate to this folder.
2. **Review the Configuration Variables**: Open `embedded_logic.py` and inspect the parameters at the top (`RADIUS_M`, `BATTERY_CUTOFF_V`, etc.). These contain no magic numbers.
3. **Execute the automated Test Scenario**: Run the Python script that feeds synthetic time-series sensor data into the controller loop:
   ```bash
   python test_scenario.py
   ```
4. **Interpret Output**: You will see a 1Hz cyclic log output printed out, simulating the serial terminal output of a microcontroller. It will demonstrate exactly how the state machine toggles based on the physical inputs being spoofed over time.

## Test Scenario Verifications

The `test_scenario.py` runner automatically asserts the following behaviors mathematically without human intervention:

1. Validates the `BEACON` pin goes `HIGH` exclusively on geofence exits, and automatically shuts off natively after exactly `100ms` without blocking the main loop execution.
2. Validates that exiting/entering multiple times generates only the correct absolute number of beacon pulses (`2` pulses for `2` exits).
3. Validates the hardware safety interlock: The animal is forced strictly OUTSIDE the geofence, keeping the `PUMP` pin ON. The runner then dynamically slides the battery voltage to `3.0V`, and asserts that the `PUMP` pin disables itself safely ignoring the State Machine request.
