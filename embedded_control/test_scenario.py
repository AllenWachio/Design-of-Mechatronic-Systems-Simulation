from embedded_logic import CollarController

def run_test_scenario():
    print("=" * 60)
    print("STARTING HIL TEST SCENARIO")
    print("=" * 60)
    controller = CollarController()
    
    # ----------------------------------------------------
    # SCENARIO PARAMS
    # ----------------------------------------------------
    dt_ms = 10  # Hardware loop runs at 100Hz
    
    # We will simulate a sequence of events over time.
    # [duration_ms, target_x, target_y, target_v]
    sequence = [
        # 1. Start inside geofence with full battery (5 seconds)
        {"duration": 5000, "x": 0.0, "y": 0.0, "v": 4.2},
        
        # 2. Walk outside geofence -> Triggers Beacon #1 & Pump turns ON (5 seconds)
        {"duration": 5000, "x": 120.0, "y": 0.0, "v": 4.1},
        
        # 3. Walk back inside geofence -> Pump turns OFF (5 seconds)
        {"duration": 5000, "x": 50.0, "y": 0.0, "v": 4.0},
        
        # 4. Walk outside geofence again -> Triggers Beacon #2 & Pump turns ON (5 seconds)
        {"duration": 5000, "x": 0.0, "y": 130.0, "v": 3.9},
        
        # 5. Low Battery Event while outside! -> Safety cutoff must turn disabled Pump OFF (5 seconds)
        {"duration": 5000, "x": 0.0, "y": 130.0, "v": 3.0},
    ]

    # ----------------------------------------------------
    # RUN MAIN LOOP
    # ----------------------------------------------------
    current_x, current_y, current_v = 0.0, 0.0, 4.2
    
    for phase, step in enumerate(sequence):
        print(f"\n--- Entering Scenario Phase {phase + 1} ---")
        
        target_x = step["x"]
        target_y = step["y"]
        target_v = step["v"]
        
        steps = step["duration"] // dt_ms
        
        # Linear interpolation step sizes for smooth physical transitions
        dx = (target_x - current_x) / steps
        dy = (target_y - current_y) / steps
        dv = (target_v - current_v) / steps
        
        for _ in range(steps):
            current_x += dx
            current_y += dy
            current_v += dv
            
            # Step the firmware
            controller.loop(current_x, current_y, current_v, dt_ms)
            
            # Sub-millisecond Beacon Validations
            # If the beacon triggers, verify it shuts off mathematically after 100ms
            if controller.beacon_pin:
                elapsed_beacon = controller.get_time_ms() - controller.beacon_start_time
                assert elapsed_beacon <= 100, f"FAILED: Beacon pin hung HIGH for {elapsed_beacon}ms!"
                
    # ----------------------------------------------------
    # FINAL ASSERTIONS / VALIDATIONS
    # ----------------------------------------------------
    print("\n" + "=" * 60)
    print("TEST TOTALS AND ASSERTIONS")
    print("=" * 60)
    
    # 1. Total beacon pulses
    print(f"Total Beacon Pulses Fired: {controller.total_beacon_pulses} (Expected: 2)")
    assert controller.total_beacon_pulses == 2, "FAILED: Beacon pulse count incorrect."
    
    # 2. Pump safety cutoff verification
    # Last phase was OUTSIDE the geofence but LOW battery.
    print(f"Final Geofence State: {controller.state} (Expected: OUTSIDE)")
    assert controller.state == "OUTSIDE", "FAILED: State machine should be OUTSIDE."
    
    print(f"Final Pump Status: {'ON' if controller.pump_pin else 'OFF'} (Expected: OFF due to Low Battery)")
    assert controller.pump_pin is False, "FAILED: Pump failed to cut off under low voltage!"
    
    print("\n✅ ALL HARDWARE-IN-THE-LOOP TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_test_scenario()
