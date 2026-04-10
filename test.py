import matplotlib.pyplot as plt
from src.data_loader import load_train_data, add_rul_column, get_dataset_summary
from src.visualizer import (plot_single_engine, plot_engine_comparison,
                            plot_lifecycle_distribution)

# Load the data
df = load_train_data('data/train_FD001.txt')
df = add_rul_column(df)

# Print dataset summary
get_dataset_summary(df)

# 1. See all sensors for engine 1
plot_single_engine(df, engine_id=1, save_path='reports/engine_1_sensors.png')

# 2. Compare sensor_2 across 5 engines (different degradation rates)
plot_engine_comparison(df, engine_ids=[1, 20, 50, 70, 100],
                       sensor_name='sensor_2',
                       save_path='reports/sensor2_comparison.png')

# 3. How long do engines last?
plot_lifecycle_distribution(df, save_path='reports/lifecycle_distribution.png')