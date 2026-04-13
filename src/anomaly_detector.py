import pandas as pd
import numpy as np

def detect_anomalies(df):
    # Establish baseline from early engine life (first 30 cycles)
    early_life = df[df['cycle'] <= 30]['health_index']
    baseline_mean = early_life.mean()
    baseline_std = early_life.std()
    
    print(f"Baseline health: {baseline_mean:.1f} ± {baseline_std:.1f}")
    
    # Step 1: Calculate z_score FIRST
    df['z_score'] = (baseline_mean - df['health_index']) / baseline_std
    
    # Step 2: THEN use z_score in conditions
    conditions = [
        df['z_score'] >= 3.0,
        df['z_score'] >= 2.5,
        df['z_score'] >= 2.0,
    ]
    choices = ['CRITICAL', 'WARNING', 'WATCH']
    
    df['status'] = np.select(conditions, choices, default='NORMAL')
    
    return df

def get_alert_summary(df):
    """Print summary of anomaly detection results."""
    
    print("\n" + "=" * 60)
    print("ANOMALY DETECTION SUMMARY")
    print("=" * 60)
    
    # Overall status distribution
    status_counts = df['status'].value_counts()
    total = len(df)
    
    for status in ['NORMAL', 'WATCH', 'WARNING', 'CRITICAL']:
        count = status_counts.get(status, 0)
        pct = (count / total) * 100
        print(f"  {status:10s}: {count:6,} rows ({pct:5.1f}%)")
    
    print()
    
    # Per-engine: when does each engine first hit CRITICAL?
    critical = df[df['status'] == 'CRITICAL']
    if len(critical) > 0:
        first_critical = critical.groupby('engine_id')['cycle'].min()
        max_cycles = df.groupby('engine_id')['cycle'].max()
        
        # How many cycles of warning before failure?
        warning_lead = max_cycles - first_critical
        
        print(f"Engines reaching CRITICAL: {len(first_critical)} / "
              f"{df['engine_id'].nunique()}")
        print(f"Average warning lead time: {warning_lead.mean():.0f} cycles "
              f"before failure")
        print(f"Minimum lead time:         {warning_lead.min()} cycles")
        print(f"Maximum lead time:         {warning_lead.max()} cycles")
    
    print("=" * 60)