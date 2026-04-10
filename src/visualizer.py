import matplotlib.pyplot as plt 
import numpy as np
import os 

# Sensors that don't change — we'll skip these in plots
CONSTANT_SENSORS = ['sensor_1', 'sensor_5', 'sensor_10',
                    'sensor_16', 'sensor_18', 'sensor_19']


def get_useful_sensors(df):
    """Return list of sensor columns that actually vary."""
    sensor_cols = [col for col in df.columns if col.startswith('sensor_')]
    return [s for s in sensor_cols if s not in CONSTANT_SENSORS]

def plot_single_engine(df, engine_id, save_path = None):
    """
    Plot all useful sensors for one engine over its lifetime.
    This shows how sensor readings change as the engine degrades.
    """
    engine_data = df[df['engine_id'] == engine_id]
    useful_sensors = get_useful_sensors(df)

    fig, axes = plt.subplots(5, 3, figsize=(15, 16))
    fig.suptitle(f'Engine {engine_id} - Sensor Readings Over Lifetime'
                 f'({len(engine_data)} cycles)',
                 fontsize = 14,  fontweight = 'bold', y = 0.98)

    axes = axes.flatten()

    for i, sensor in enumerate(useful_sensors):
        ax = axes[i]
        ax.plot(engine_data['cycle'], engine_data[sensor],
                linewidth = 0.8, color = '#2563EB')
        ax.set_title(sensor, fontsize=10)
        ax.set_xlabel('Cycle', fontsize=8)
        ax.tick_params(labelsize=8)
        ax.grid(True, alpha=0.3)

    plt.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok = True)
        plt.savefig(save_path, dpi=150, bbox_inches = 'tight')
        print(f"Saved: {save_path}")

    plt.show()

def plot_engine_comparison (df, engine_ids, sensor_name, save_path = None):
    """
    Compare a specific sensor across multiple engines.
    Shows how different engines degrade at different rates.
    """
    fig, ax = plt.subplots(figsize=(12, 5))
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(engine_ids)))
    
    for eid, color in zip(engine_ids, colors):
        engine_data = df[df['engine_id'] == eid]
        ax.plot(engine_data['cycle'], engine_data[sensor_name],
                linewidth=0.8, color=color, alpha=0.8,
                label=f'Engine {eid} ({len(engine_data)} cycles)')
    
    ax.set_title(f'{sensor_name} — Comparison Across Engines', 
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Cycle')
    ax.set_ylabel(sensor_name)
    ax.legend(fontsize=8, loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {save_path}")
    
    plt.show()

def plot_lifecycle_distribution(df, save_path = None):
    """
    Histogram showing how long engines last before failure.
    Helps understand the spread of engine lifetimes.
    """
    lifecycles = df.groupby('engine_id')['cycle'].max()

    fig, ax = plt.subplots(figsize= (10, 5))

    ax.hist(lifecycles, bins=20, color='#2563EB', edgecolor='white', 
            alpha=0.8)
    ax.axvline(lifecycles.mean(), color='#DC2626', linestyle='--', 
                linewidth=2, label=f'Mean: {lifecycles.mean():.0f} cycles')
    ax.axvline(lifecycles.median(), color='#F59E0B', linestyle='--', 
               linewidth=2, label=f'Median: {lifecycles.median():.0f} cycles')
    
    ax.set_title('Engine Lifecycle Distribution', 
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Cycles Until Failure')
    ax.set_ylabel('Number of Engines')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {save_path}")
    
    plt.show()




