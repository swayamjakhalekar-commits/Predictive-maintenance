import matplotlib.pyplot as plt
from src.data_loader import load_train_data, add_rul_column
from src.health_index import build_features

# Load and prepare data
df = load_train_data('data/train_FD001.txt')
df = add_rul_column(df)
df = build_features(df)

# Plot Health Index for a few engines
fig, ax = plt.subplots(figsize=(12, 5))

for eid in [1, 20, 50, 70, 100]:
    engine = df[df['engine_id'] == eid]
    ax.plot(engine['cycle'], engine['health_index'],
            linewidth=1, alpha=0.8, label=f'Engine {eid}')

ax.set_title('Health Index Over Engine Lifetime', fontsize=14, fontweight='bold')
ax.set_xlabel('Cycle')
ax.set_ylabel('Health Index (100=healthy, 0=failure)')
ax.axhline(y=30, color='red', linestyle='--', alpha=0.5, label='Critical threshold')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('reports/health_index.png', dpi=150, bbox_inches='tight')
print("Saved: reports/health_index.png")
plt.show()