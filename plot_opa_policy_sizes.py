import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data
df = pd.read_csv('opa_policy_size_test.csv')

# Create the plot
plt.figure(figsize=(10, 6))
sns.boxplot(x='policy_size', y='latency_ms', data=df)
plt.title('OPA: Policy Evaluation Latency by Policy Size')
plt.xlabel('Number of Rules')
plt.ylabel('Latency (ms)')
plt.grid(True, alpha=0.3)

# Save the figure
plt.savefig('opa_latency_by_policy_size.png', dpi=300, bbox_inches='tight')
print("Graph saved to opa_latency_by_policy_size.png")

# Print summary
print("\nSummary Statistics:")
print(df.groupby('policy_size')['latency_ms'].describe().round(3))
