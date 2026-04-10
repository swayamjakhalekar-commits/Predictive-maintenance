import  pandas as pd
import numpy as np

def load_train_data(filepath):
    """
    Load the NASA C-MAPSS training dataset.
    
    The file has no header row - it's space-separated with 26 columns:
    - Column 1: engine_id (which engine, 1-100)
    - Column 2: cycle (time step for that engine)
    - Columns 3-5: operational_setting_1, 2, 3
    - Columns 6-26: sensor_1 through sensor_21
    """
    
    #Define column names (the file has no header)
    column_names = ['engine_id', 'cycle']
    column_names += [f'op_setting_{i}' for i in range (1, 4)]
    column_names += [f'sensor_{i}' for i in range (1, 22)]

    # Read the space-separated file

    df = pd.read_csv(
    filepath, 
    sep=r'\s+',                  # one or more whitespace characters
    header= None,                # no header row in the file
    names = column_names         # assign our column names
    ) 

    return df

def add_rul_column(df):
    """
    Add Remaining Useful Life (RUL) to each row.
    
    For training data, we know when each engine failed.
    The last cycle for each engine = failure point (RUL = 0).
    We count backwards from there.
    
    Example: Engine 1 has 192 cycles
    - Cycle 1:   RUL = 191
    - Cycle 2:   RUL = 190
    - ...
    - Cycle 192: RUL = 0  (failure!)
    """
    # Find the max cycle for each engine (= when it failed)
    max_cycles = df.groupby('engine_id')['cycle'].max()

    # Merge back and calculate RUL
    df = df.merge(
        max_cycles.rename('max_cycle'),
        on = 'engine_id'
    )
    df['RUL'] = df['max_cycle'] - df['cycle']
    df.drop('max_cycle', axis = 1, inplace=True)

    return df

def get_dataset_summary(df):
    """Print a useful summary of the dataset."""

    print("=" * 60)
    print("NASA C-MAPSS TURBOFAN ENGINE DATASET SUMMARY")
    print("=" * 60)
    print(f"Total rows:        {len(df) :,}")
    print(f"Total engines:     {df['engine_id'].unique()}")
    print(f"Total sensor:      21")
    print(f"Total features:    {len(df.columns)}")
    print()

    # Engine lifecycle stats
    cycles = df.groupby('engine_id')['cycle'].max()
    print("ENGINE LIFECYCLE (cycles until failure):")
    print(f"  Shortest life:     {cycles.min()} cycles")
    print(f"  Longest life:      {cycles.max()} cycles")
    print(f"  Average life:      {cycles.mean():.1f} cycles")
    print(f"  Median life:       {cycles.median():.1f} cycles")
    print()

    # Show first few rows
    print("First 5 ROWS:")
    print(df.head().to_string())
    print()

    # Show which sensors actually vary (some are constant!)
    print("SENSOR VARIABILITY (std deviation):")
    sensor_cols = [col for col in df.columns if col.startswith('sensor_')]
    stds = df[sensor_cols].std().round(4)
    constant = stds[stds < 0.001]
    varying = stds[stds >= 0.001]
    print(f"  Sensors with variation:  {len(varying)} → useful")
    print(f"  Nearly constant sensors: {len(constant)} → can ignore")
    if len(constant) > 0:
        print(f"    → {list(constant.index)}")
    print("=" * 60)