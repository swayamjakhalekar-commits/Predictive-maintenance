import numpy as np
from sklearn.linear_model import LinearRegression


def estimate_rul(df, engine_id, failure_threshold=30):
    """
    Estimate Remaining Useful Life using linear regression.
    
    Key improvement: predict when health hits the CRITICAL threshold (30),
    not when it hits 0. This is more realistic — engines are pulled from
    service at the warning threshold, not at total destruction.
    """
    engine = df[df['engine_id'] == engine_id].copy()
    
    if len(engine) == 0:
        return None
    
    # Use last 30 cycles for trend estimation (or all if less than 30)
    window = min(30, len(engine))
    recent = engine.tail(window)
    
    # Fit linear regression: cycle → health_index
    X = recent['cycle'].values.reshape(-1, 1)
    y = recent['health_index'].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    slope = model.coef_[0]
    current_health = engine['health_index'].iloc[-1]
    current_cycle = engine['cycle'].iloc[-1]
    actual_rul = engine['RUL'].iloc[-1]
    
    # Extrapolate: when does health hit the failure threshold?
    if slope < 0:
        cycles_to_threshold = (current_health - failure_threshold) / abs(slope)
        estimated_rul = max(0, int(cycles_to_threshold))
        # Cap at reasonable maximum (no engine lasts > 400 cycles)
        estimated_rul = min(estimated_rul, 400)
    else:
        estimated_rul = 400  # not declining = cap at max
    
    return {
        'engine_id': engine_id,
        'current_cycle': current_cycle,
        'current_health': round(current_health, 1),
        'slope': round(slope, 4),
        'estimated_rul': estimated_rul,
        'actual_rul': actual_rul,
        'error': estimated_rul - actual_rul
    }


def evaluate_rul_accuracy(df):
    """
    Evaluate RUL estimation across all engines.
    Tests at the midpoint of each engine's life.
    """
    results = []
    
    for eid in df['engine_id'].unique():
        engine = df[df['engine_id'] == eid]
        
        # Test at 50% of engine life (halfway point)
        midpoint = len(engine) // 2
        partial_df = df[
            (df['engine_id'] != eid) | 
            (df['cycle'] <= engine['cycle'].iloc[midpoint])
        ]
        
        result = estimate_rul(partial_df, eid)
        if result:
            results.append(result)
    
    if not results:
        return None
    
    errors = [abs(r['error']) for r in results]
    
    print("\n" + "=" * 60)
    print("RUL ESTIMATION ACCURACY (tested at 50% engine life)")
    print("=" * 60)
    print(f"Engines tested:     {len(results)}")
    print(f"Mean absolute error: {np.mean(errors):.1f} cycles")
    print(f"Median abs error:    {np.median(errors):.1f} cycles")
    print(f"Best prediction:     {min(errors):.0f} cycles off")
    print(f"Worst prediction:    {max(errors):.0f} cycles off")
    print("=" * 60)
    
    return results