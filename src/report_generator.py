import os
import base64
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for saving plots
import matplotlib.pyplot as plt


def fig_to_base64(fig):
    """Convert a matplotlib figure to base64 string for embedding in HTML."""
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    plt.close(fig)
    return img_base64


def generate_health_plot(df, engine_id):
    """Generate health index plot with status colors for one engine."""
    engine = df[df['engine_id'] == engine_id]
    colors = {'NORMAL': 'green', 'WATCH': 'gold', 'WARNING': 'orange', 'CRITICAL': 'red'}
    
    fig, ax = plt.subplots(figsize=(12, 4))
    for status, color in colors.items():
        mask = engine['status'] == status
        ax.scatter(engine.loc[mask, 'cycle'], engine.loc[mask, 'health_index'],
                   c=color, s=15, label=status, alpha=0.7)
    
    ax.set_title(f'Engine {engine_id} — Health Index', fontsize=13, fontweight='bold')
    ax.set_xlabel('Cycle')
    ax.set_ylabel('Health Index')
    ax.axhline(y=30, color='red', linestyle='--', alpha=0.4, label='Critical threshold')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    return fig_to_base64(fig)


def generate_sensor_plot(df, engine_id, sensors):
    """Generate a plot of key sensors for one engine."""
    engine = df[df['engine_id'] == engine_id]
    
    fig, axes = plt.subplots(2, 3, figsize=(14, 7))
    fig.suptitle(f'Engine {engine_id} — Key Sensor Trends', fontsize=13, fontweight='bold')
    axes = axes.flatten()
    
    for i, sensor in enumerate(sensors[:6]):
        ax = axes[i]
        ax.plot(engine['cycle'], engine[sensor], linewidth=0.8, color='steelblue')
        ax.set_title(sensor, fontsize=10)
        ax.set_xlabel('Cycle')
        ax.tick_params(labelsize=8)
        
        # Highlight danger zone
        danger = engine[engine['RUL'] <= 30]
        if len(danger) > 0:
            ax.axvspan(danger['cycle'].min(), danger['cycle'].max(),
                       alpha=0.15, color='red')
    
    plt.tight_layout()
    return fig_to_base64(fig)


def generate_report(df, engine_id, rul_result, output_path):
    """
    Generate a complete HTML report for one engine.
    All plots are embedded as base64 — no external image files needed.
    """
    engine = df[df['engine_id'] == engine_id]
    max_cycle = engine['cycle'].max()
    current_health = engine['health_index'].iloc[-1]
    current_status = engine['status'].iloc[-1]
    
    # Status counts for this engine
    status_counts = engine['status'].value_counts()
    first_warning = engine[engine['status'].isin(['WARNING', 'CRITICAL'])]
    first_warning_cycle = first_warning['cycle'].min() if len(first_warning) > 0 else 'N/A'
    
    # Generate plots
    key_sensors = ['sensor_2', 'sensor_3', 'sensor_4', 'sensor_7', 'sensor_11', 'sensor_14']
    health_img = generate_health_plot(df, engine_id)
    sensor_img = generate_sensor_plot(df, engine_id, key_sensors)
    
    # Status color mapping
    status_color = {
        'NORMAL': '#27ae60', 'WATCH': '#f1c40f',
        'WARNING': '#e67e22', 'CRITICAL': '#e74c3c'
    }
    color = status_color.get(current_status, '#333')
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Engine {engine_id} — Predictive Maintenance Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f5f6fa; color: #2c3e50; line-height: 1.6; }}
        .container {{ max-width: 960px; margin: 0 auto; padding: 24px; }}
        .header {{ background: linear-gradient(135deg, #2c3e50, #34495e); color: white; padding: 32px; border-radius: 12px; margin-bottom: 24px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 8px; }}
        .header p {{ opacity: 0.85; font-size: 14px; }}
        .cards {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }}
        .card {{ background: white; border-radius: 10px; padding: 20px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .card .value {{ font-size: 28px; font-weight: 700; margin: 8px 0; }}
        .card .label {{ font-size: 12px; color: #7f8c8d; text-transform: uppercase; letter-spacing: 1px; }}
        .status-badge {{ display: inline-block; padding: 4px 16px; border-radius: 20px; color: white; font-weight: 600; font-size: 14px; }}
        .section {{ background: white; border-radius: 10px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .section h2 {{ font-size: 18px; margin-bottom: 16px; color: #2c3e50; border-bottom: 2px solid #ecf0f1; padding-bottom: 8px; }}
        .section img {{ width: 100%; border-radius: 8px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
        th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid #ecf0f1; font-size: 14px; }}
        th {{ background: #f8f9fa; font-weight: 600; color: #34495e; }}
        .footer {{ text-align: center; padding: 24px; color: #95a5a6; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Predictive Maintenance Report</h1>
            <p>Engine {engine_id} — NASA C-MAPSS Turbofan Engine Degradation Analysis</p>
        </div>
        
        <div class="cards">
            <div class="card">
                <div class="label">Total Cycles</div>
                <div class="value">{max_cycle}</div>
            </div>
            <div class="card">
                <div class="label">Health Index</div>
                <div class="value" style="color: {color}">{current_health:.1f}</div>
            </div>
            <div class="card">
                <div class="label">Current Status</div>
                <div class="value"><span class="status-badge" style="background: {color}">{current_status}</span></div>
            </div>
            <div class="card">
                <div class="label">Est. RUL</div>
                <div class="value">{rul_result['estimated_rul']}</div>
                <div class="label">cycles remaining</div>
            </div>
        </div>
        
        <div class="section">
            <h2>Health Index Over Time</h2>
            <img src="data:image/png;base64,{health_img}" alt="Health Index Plot"/>
        </div>
        
        <div class="section">
            <h2>Key Sensor Trends</h2>
            <img src="data:image/png;base64,{sensor_img}" alt="Sensor Trends"/>
        </div>
        
        <div class="section">
            <h2>Anomaly Detection Summary</h2>
            <table>
                <tr><th>Status</th><th>Cycles</th><th>Percentage</th></tr>
                <tr><td>NORMAL</td><td>{status_counts.get('NORMAL', 0)}</td><td>{status_counts.get('NORMAL', 0)/max_cycle*100:.1f}%</td></tr>
                <tr><td>WATCH</td><td>{status_counts.get('WATCH', 0)}</td><td>{status_counts.get('WATCH', 0)/max_cycle*100:.1f}%</td></tr>
                <tr><td>WARNING</td><td>{status_counts.get('WARNING', 0)}</td><td>{status_counts.get('WARNING', 0)/max_cycle*100:.1f}%</td></tr>
                <tr><td>CRITICAL</td><td>{status_counts.get('CRITICAL', 0)}</td><td>{status_counts.get('CRITICAL', 0)/max_cycle*100:.1f}%</td></tr>
            </table>
        </div>
        
        <div class="section">
            <h2>RUL Estimation</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Current Cycle</td><td>{rul_result['current_cycle']}</td></tr>
                <tr><td>Health Index</td><td>{rul_result['current_health']}</td></tr>
                <tr><td>Degradation Rate</td><td>{rul_result['slope']} per cycle</td></tr>
                <tr><td>Estimated RUL</td><td>{rul_result['estimated_rul']} cycles</td></tr>
                <tr><td>Actual RUL</td><td>{rul_result['actual_rul']} cycles</td></tr>
            </table>
        </div>
        
        <div class="section">
            <h2>Recommendation</h2>
            <p>{'⚠️ IMMEDIATE ACTION REQUIRED: Engine health is critical. Schedule maintenance within ' + str(rul_result["estimated_rul"]) + ' cycles.' if current_status == 'CRITICAL' else '🟡 Monitor closely. Engine showing early signs of degradation.' if current_status in ['WARNING', 'WATCH'] else '✅ Engine operating within normal parameters. Continue routine monitoring.'}</p>
        </div>
        
        <div class="footer">
            <p>Generated by Predictive Maintenance Alert System | Swayam Jakhalekar</p>
        </div>
    </div>
</body>
</html>"""
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"Report saved: {output_path}")