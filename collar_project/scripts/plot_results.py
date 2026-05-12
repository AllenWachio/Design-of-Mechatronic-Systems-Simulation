import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.use('Agg')

def plot_all(data, config, save_path="results.png"):
    t = np.array(data['t'])
    
    fig, axs = plt.subplots(3, 2, figsize=(12, 12))
    fig.subplots_adjust(hspace=0.4, wspace=0.3)
    
    # 1. XY plot
    ax = axs[0,0]
    circle = plt.Circle((0, 0), config.geofence_radius_m, color='r', fill=False, linestyle='--', label='Geofence')
    ax.add_patch(circle)
    ax.plot(data['x_true'], data['y_true'], 'k-', label='True Trajectory')
    ax.scatter(data['x_est'], data['y_est'], c='b', s=5, label='GPS Est', alpha=0.5)
    ax.set_aspect('equal')
    ax.set_title("Trajectory Map")
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Y (m)")
    ax.grid(True)
    ax.legend(loc="lower right")
    
    # 2. Geofence flag vs time
    ax = axs[0,1]
    ax.plot(t, data['pump_enable'], 'b-', lw=2)
    ax.set_title("Geofence Flag / Pump Enable")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Enable (0/1)")
    ax.grid(True)
    ax.set_ylim(-0.2, 1.2)
    
    # 3. Pump pressure vs time
    ax = axs[1,0]
    ax.plot(t, data['fluid_P'], 'k-', lw=2, label='True P')
    ax.plot(t, data['P_sens'], 'r-', lw=1, alpha=0.5, label='Measured P')
    ax.set_title("Pump Pressure")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Pressure (Pa)")
    ax.grid(True)
    ax.legend()
    
    # 4. Reservoir Volume
    ax = axs[1,1]
    v_res_ml = np.array(data['V_res']) * 1e6
    ax.plot(t, v_res_ml, 'c-', lw=2)
    ax.set_title("Reservoir Volume")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Volume (mL)")
    ax.grid(True)
    
    # 5. Battery SOC vs time
    ax = axs[2,0]
    soc_pct = np.array(data['soc']) * 100
    ax.plot(t, soc_pct, 'g-', lw=2)
    ax.set_title("Battery SOC")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("State of Charge (%)")
    ax.grid(True)
    
    # 6. Beacon
    ax = axs[2,1]
    ax.stem(t, data['beacon'], basefmt=" ")
    ax.set_title("Beacon Event")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Event")
    ax.grid(True)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    print(f"Plot saved to {save_path}")
