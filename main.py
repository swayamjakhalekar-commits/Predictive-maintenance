import matplotlib.pyplot as plt
from src.data_loader import load_train_data, add_rul_column
from src.health_index import build_features
from src.anomaly_detector import detect_anomalies, get_alert_summary
from src.rul_estimator import estimate_rul, evaluate_rul_accuracy

# Load, prepare, and engineer features
df = load_train_data('data/train_FD001.txt')
df = add_rul_column(df)
df = build_features(df)

# Detect anomalies
df = detect_anomalies(df)
get_alert_summary(df)

# Test RUL estimation on one engine
result = estimate_rul(df, engine_id=1)
print(f"\nEngine 1 RUL estimate: {result['estimated_rul']} cycles "
      f"(actual: {result['actual_rul']})")

# Evaluate across all engines
results = evaluate_rul_accuracy(df)

# Plot: Engine 1 health index with status colors
engine1 = df[df['engine_id'] == 1]
colors = {'NORMAL': 'green', 'WATCH': 'gold', 'WARNING': 'orange', 'CRITICAL': 'red'}

fig, ax = plt.subplots(figsize=(14, 5))
for status, color in colors.items():
    mask = engine1['status'] == status
    ax.scatter(engine1.loc[mask, 'cycle'], engine1.loc[mask, 'health_index'],
               c=color, s=10, label=status, alpha=0.7)

ax.set_title('Engine 1 — Health Index with Anomaly Detection',
             fontsize=14, fontweight='bold')
ax.set_xlabel('Cycle')
ax.set_ylabel('Health Index')
ax.legend()
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('reports/anomaly_detection.png', dpi=150, bbox_inches='tight')
print("\nSaved: reports/anomaly_detection.png")
plt.show()