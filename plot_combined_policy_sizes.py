import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load both datasets
balana_df = pd.read_csv('policy_size_test.csv')
opa_df = pd.read_csv('opa_policy_size_test.csv')

# Add engine column
balana_df['engine'] = 'Balana'
opa_df['engine'] = 'OPA'

# Combine
combined = pd.concat([balana_df, opa_df])

# Create the plot
plt.figure(figsize=(12, 6))
sns.boxplot(x='policy_size', y='latency_ms', hue='engine', data=combined)
plt.title('Balana vs OPA: Policy Evaluation Latency by Policy Size', fontsize=14)
plt.xlabel('Number of Rules', fontsize=12)
plt.ylabel('Latency (ms)', fontsize=12)
plt.grid(True, alpha=0.3)
plt.legend(title='Engine')

# Save the figure
plt.savefig('combined_latency_by_policy_size.png', dpi=300, bbox_inches='tight')
print("Graph saved to combined_latency_by_policy_size.png")
