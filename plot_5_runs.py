import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data
df = pd.read_csv('engine_comparison_all_runs.csv')

# Create the plot
plt.figure(figsize=(12, 6))
sns.boxplot(x='engine', y='latency_ms', hue='run', data=df)
plt.title('OPA vs Balana: Performance Comparison (5 runs x 1000 iterations)', fontsize=14)
plt.xlabel('Policy Engine', fontsize=12)
plt.ylabel('Latency (ms)', fontsize=12)
plt.grid(True, alpha=0.3)
plt.legend(title='Run Number')

# Save the figure
plt.savefig('engine_comparison_5_runs.png', dpi=300, bbox_inches='tight')
print("Graph saved to engine_comparison_5_runs.png")
