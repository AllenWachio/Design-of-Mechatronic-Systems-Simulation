import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.config import Config
from simulation.coordinator import Coordinator

def main():
    config_path = os.path.join(os.path.dirname(__file__), "../config/config.json")
    config = Config(config_path)
    coord = Coordinator(config)
    
    # Global target position (controlled by mouse)
    target_pos = {'x': 0.0, 'y': 0.0}
    # Current animated animal position
    curr_pos = {'x': 0.0, 'y': 0.0}
    
    fig, axs = plt.subplots(3, 2, figsize=(12, 12))
    fig.subplots_adjust(hspace=0.4, wspace=0.3)
    
    def on_click(event):
        if event.inaxes == axs[0,0] and event.button == 1:
            target_pos['x'] = event.xdata
            target_pos['y'] = event.ydata
    
    # We allow moving the animal with the mouse as well (continuous drag)
    def on_motion(event):
        if event.inaxes == axs[0,0] and event.button == 1:
            target_pos['x'] = event.xdata
            target_pos['y'] = event.ydata
            
    fig.canvas.mpl_connect('button_press_event', on_click)
    fig.canvas.mpl_connect('motion_notify_event', on_motion)

    # Setup 1. XY Plot (Interactive)
    ax_xy = axs[0,0]
    circle = plt.Circle((0, 0), config.geofence_radius_m, color='r', fill=False, linestyle='--', label='Geofence')
    ax_xy.add_patch(circle)
    line_true, = ax_xy.plot([], [], 'k-', label='True Trk')
    scatter_est = ax_xy.scatter([], [], c='b', s=5, label='GPS Est', alpha=0.5)
    animal_pos_plot, = ax_xy.plot([], [], 'go', markersize=10, label='Animal (Drag me)')
    target_plot, = ax_xy.plot([], [], 'rx', markersize=8, label='Target')
    
    ax_xy.set_aspect('equal')
    ax_xy.set_xlim(-150, 150)
    ax_xy.set_ylim(-150, 150)
    ax_xy.set_title("Interactive Trajectory (Drag Mouse)")
    ax_xy.set_xlabel("X (m)")
    ax_xy.set_ylabel("Y (m)")
    ax_xy.grid(True)
    ax_xy.legend(loc="lower right")
    
    # Setup 2. Geofence flag vs time
    ax_flag = axs[0,1]
    line_flag, = ax_flag.plot([], [], 'b-', lw=2)
    ax_flag.set_ylim(-0.2, 1.2)
    ax_flag.set_title("Geofence Flag / Pump Enable")
    ax_flag.set_ylabel("Enable (0/1)")
    ax_flag.grid(True)
    
    # Setup 3. Pump pressure vs time
    ax_p = axs[1,0]
    line_p, = ax_p.plot([], [], 'k-', lw=2, label='True P')
    ax_p.set_ylim(0, 1500)
    ax_p.set_title("Pump Pressure")
    ax_p.set_ylabel("Pressure (Pa)")
    ax_p.grid(True)
    
    # Setup 4. Reservoir Volume vs time
    ax_res = axs[1,1]
    line_res, = ax_res.plot([], [], 'c-', lw=2)
    ax_res.set_ylim(-10, config.reservoir_capacity_m3 * 1e6 + 10)
    ax_res.set_title("Reservoir Volume")
    ax_res.set_ylabel("Volume (mL)")
    ax_res.grid(True)
    
    # Setup 5. Battery SOC vs time
    ax_soc = axs[2,0]
    line_soc, = ax_soc.plot([], [], 'g-', lw=2)
    ax_soc.set_ylim(80, 102)
    ax_soc.set_title("Battery SOC")
    ax_soc.set_xlabel("Time (s)")
    ax_soc.set_ylabel("SOC (%)")
    ax_soc.grid(True)
    
    # Setup 6. Beacon
    ax_b = axs[2,1]
    line_b, = ax_b.plot([], [], 'mo', markersize=5)
    ax_b.set_ylim(-0.2, 1.2)
    ax_b.set_title("Beacon Event")
    ax_b.set_xlabel("Time (s)")
    ax_b.grid(True)

    # 1 simulation second per display frame (1000 * 0.001 steps)
    steps_per_frame = 1000  
    t_window = 10.0 # 10 second scrolling window
    
    print("Starting interactive live animation... Drag the green dot on the map!")

    def init():
        return line_true, scatter_est, animal_pos_plot, target_plot, line_flag, line_p, line_soc, line_b, line_res

    def update(frame):
        # Step simulation to catch up to this visual frame
        for _ in range(steps_per_frame):
            # Move animal towards target smoothly
            dx = target_pos['x'] - curr_pos['x']
            dy = target_pos['y'] - curr_pos['y']
            
            curr_pos['x'] += dx * 0.0005 # move relatively slow per 1ms step
            curr_pos['y'] += dy * 0.0005
            
            coord.step_interactive(curr_pos['x'], curr_pos['y'])
            
        data = coord.logger.get_data()
        t_arr = np.array(data['t'])
        current_time = t_arr[-1]
        
        # Scrolling X Axis
        x_min = max(0, current_time - t_window)
        x_max = max(t_window, current_time)
        ax_flag.set_xlim(x_min, x_max)
        ax_p.set_xlim(x_min, x_max)
        ax_res.set_xlim(x_min, x_max)
        ax_soc.set_xlim(x_min, x_max)
        ax_b.set_xlim(x_min, x_max)
        
        # We only plot the trailing 10 seconds to keep performance high
        start_idx = max(0, len(t_arr) - int((t_window + 2) / coord.dt))
        t_curr = t_arr[start_idx:]
        
        # 1. XY Update
        line_true.set_data(data['x_true'][start_idx:], data['y_true'][start_idx:])
        scatter_est.set_offsets(np.c_[data['x_est'][start_idx:], data['y_est'][start_idx:]])
        animal_pos_plot.set_data([curr_pos['x']], [curr_pos['y']])
        target_plot.set_data([target_pos['x']], [target_pos['y']])
        
        # 2. Flag
        line_flag.set_data(t_curr, data['pump_enable'][start_idx:])
        
        # 3. Pressure
        line_p.set_data(t_curr, data['fluid_P'][start_idx:])
        
        # 4. Reservoir (mL)
        v_res_ml = np.array(data['V_res'][start_idx:]) * 1e6
        line_res.set_data(t_curr, v_res_ml)
        
        # 5. SOC
        soc_pct = np.array(data['soc'][start_idx:]) * 100
        line_soc.set_data(t_curr, soc_pct)
        # auto-adjust soc bounds
        ax_soc.set_ylim(np.min(soc_pct)-1, max(100.5, np.max(soc_pct)+1))
        
        # 6. Beacon
        line_b.set_data(t_curr, data['beacon'][start_idx:])
        
        return line_true, scatter_est, animal_pos_plot, target_plot, line_flag, line_p, line_soc, line_b, line_res

    ani = animation.FuncAnimation(fig, update, frames=None, init_func=init, blit=False, interval=20, cache_frame_data=False)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
