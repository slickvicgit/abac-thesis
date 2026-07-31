#!/usr/bin/env python3
"""
Generate Figures 4.2 and 4.3 for Thesis
Concurrency and Throughput Visualisations
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load your concurrency data
# Replace the data below with your actual concurrency results
# If you have a CSV file, use: df = pd.read_csv('your_concurrency_file.csv')

# Example data structure (replace with your actual data)
data = {
    'concurrency': [1, 10, 50, 200],
    'mean_latency_ms': [2.1, 2.3, 2.8, 4.5],
    'throughput_req_per_sec': [1.0, 9.8, 48.0, 180.0]
}
df = pd.DataFrame(data)

# ---- Figure 4.2: Latency by Concurrency Level ----
plt.figure(figsize=(10, 6))
sns.barplot(x='concurrency', y='mean_latency_ms', data=df, color='skyblue')
plt.title('ABAC Policy Evaluation Latency by Concurrency Level', fontsize=14)
plt.xlabel('Concurrency Level (requests/second)', fontsize=12)
plt.ylabel('Mean Latency (ms)', fontsize=12)
plt.grid(True, alpha=0.3)
# Add value labels on top of bars
for i, row in df.iterrows():
    plt.text(row['concurrency'], row['mean_latency_ms'] + 0.1, 
             f"{row['mean_latency_ms']:.1f} ms", ha='center', va='bottom')
plt.savefig('figure_4.2_latency_by_concurrency.png', dpi=300, bbox_inches='tight')
print("Figure 4.2 saved as: figure_4.2_latency_by_concurrency.png")

# ---- Figure 4.3: Throughput vs. Concurrency Level ----
plt.figure(figsize=(10, 6))
sns.lineplot(x='concurrency', y='throughput_req_per_sec', data=df, marker='o', linewidth=2)
plt.title('ABAC Throughput vs. Concurrency Level', fontsize=14)
plt.xlabel('Concurrency Level (requests/second)', fontsize=12)
plt.ylabel('Throughput (requests/second)', fontsize=12)
plt.grid(True, alpha=0.3)
# Add value labels on points
for i, row in df.iterrows():
    plt.text(row['concurrency'], row['throughput_req_per_sec'] + 2, 
             f"{row['throughput_req_per_sec']:.0f}", ha='center', va='bottom')
plt.savefig('figure_4.3_throughput_by_concurrency.png', dpi=300, bbox_inches='tight')
print("Figure 4.3 saved as: figure_4.3_throughput_by_concurrency.png")

# ---- Optional: Combined Figure for Clarity ----
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Subplot 1: Latency
sns.barplot(x='concurrency', y='mean_latency_ms', data=df, ax=ax1, color='skyblue')
ax1.set_title('Latency by Concurrency Level')
ax1.set_xlabel('Concurrency (req/s)')
ax1.set_ylabel('Mean Latency (ms)')
ax1.grid(True, alpha=0.3)

# Subplot 2: Throughput
sns.lineplot(x='concurrency', y='throughput_req_per_sec', data=df, ax=ax2, marker='o', linewidth=2)
ax2.set_title('Throughput vs. Concurrency Level')
ax2.set_xlabel('Concurrency (req/s)')
ax2.set_ylabel('Throughput (req/s)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('figure_4.2_4.3_combined.png', dpi=300, bbox_inches='tight')
print("Combined figures saved as: figure_4.2_4.3_combined.png")

plt.show()
