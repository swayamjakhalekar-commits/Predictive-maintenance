import pandas as pd
import numpy as np

# Sensors that are nearly constant (no useful info)
CONSTANT_SENSORS = ['sensor_1', 'sensor_5', 'sensor_10',
                    'sensor_16', 'sensor_18', 'sensor_19']


def get_useful_sensors(df):
    """Return list of sensor columns that actually vary."""
    sensor_cols = [col for col in df.columns if col.startswith('sensor_')]
    return [s for s in sensor_cols if s not in CONSTANT_SENSORS]


def add_rolling_features(df, window=21):
    """
    Add rolling statistics for each useful sensor.
    
    Why rolling stats?
    Raw sensor data is noisy (jumps up and down every cycle).
    Rolling mean smooths the noise → reveals the true trend.
    Rolling std shows how unstable the sensor is becoming.
    
    Window=21 means we average over 21 cycles (~10% of avg engine life).
    """
    useful_sensors = get_useful_sensors(df)
    
    for sensor in useful_sensors:
        # Rolling mean — smoothed trend
        df[f'{sensor}_rolling_mean'] = (
            df.groupby('engine_id')[sensor]
            .transform(lambda x: x.rolling(window=window, min_periods=1).mean())
        )
        
        # Rolling std — increasing std = sensor becoming unstable
        df[f'{sensor}_rolling_std'] = (
            df.groupby('engine_id')[sensor]
            .transform(lambda x: x.rolling(window=window, min_periods=1).std())
        )
    
    # Fill any NaN from early cycles (not enough data for full window)
    df.fillna(0, inplace=True)
    
    return df


def add_rate_of_change(df):
    """
    Add rate of change (derivative) for each useful sensor.
    
    A sudden increase in rate of change = degradation accelerating.
    This is like checking: "is this sensor changing faster than before?"
    """
    useful_sensors = get_useful_sensors(df)
    
    for sensor in useful_sensors:
        df[f'{sensor}_rate'] = (
            df.groupby('engine_id')[sensor]
            .transform(lambda x: x.diff().fillna(0))
        )
    
    return df


def compute_health_index(df):
    """
    Compute a composite Health Index (0-100) for each row.
    
    How it works:
    1. For each useful sensor, normalize it to 0-1 range PER ENGINE
       (0 = value at start of life, 1 = value at end of life)
    2. Average all normalized sensors → single degradation score
    3. Invert and scale to 0-100 (100 = healthy, 0 = about to fail)
    
    This is a simple but effective approach used in real condition
    monitoring systems.
    """
    useful_sensors = get_useful_sensors(df)
    
    normalized_scores = []
    
    for sensor in useful_sensors:
        # Normalize each sensor per engine to [0, 1]
        col = f'{sensor}_normalized'
        df[col] = df.groupby('engine_id')[sensor].transform(
            lambda x: (x - x.iloc[0]) / (x.iloc[-1] - x.iloc[0]) 
            if (x.iloc[-1] - x.iloc[0]) != 0 else 0
        )
        # Clip to [0, 1] — noise can push values slightly outside
        df[col] = df[col].clip(0, 1)
        normalized_scores.append(col)
    
    # Average all normalized sensors → degradation score (0=healthy, 1=failed)
    df['degradation_score'] = df[normalized_scores].mean(axis=1)
    
    # Invert to health index: 100 = perfect health, 0 = failure
    df['health_index'] = (1 - df['degradation_score']) * 100
    
    # Clean up temporary normalized columns
    df.drop(columns=normalized_scores, inplace=True)
    
    return df


def build_features(df):
    """
    Master function: runs all feature engineering steps in order.
    """
    print("Adding rolling features...")
    df = add_rolling_features(df)
    
    print("Adding rate of change...")
    df = add_rate_of_change(df)
    
    print("Computing health index...")
    df = compute_health_index(df)
    
    print(f"Total features now: {len(df.columns)}")
    print("Feature engineering complete!")
    
    return df