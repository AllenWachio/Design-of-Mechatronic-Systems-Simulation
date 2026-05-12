import sys
sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), "..")))
from config.config import Config
from simulation.coordinator import Coordinator
from scripts.plot_results import plot_all
import csv

import os

def main():
    config_path = os.path.join(os.path.dirname(__file__), "../config/config.json")
    config = Config(config_path)
    coord = Coordinator(config)
    print("Running simulation...")
    data = coord.run()
    print("Simulation complete. Plotting...")
    plot_path = os.path.join(os.path.dirname(__file__), "../results/results.png")
    plot_all(data, config, plot_path)
    
    # Save to CSV for analysis
    csv_path = os.path.join(os.path.dirname(__file__), "..", "results", "simulation_data.csv")
    keys = list(data.keys())
    length = len(data['t'])
    with open(csv_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(keys)
        for i in range(length):
            writer.writerow([data[k][i] for k in keys])
    print(f"Data successfully exported to {csv_path}")

if __name__ == "__main__":
    main()
