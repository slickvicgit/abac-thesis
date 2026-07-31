#!/usr/bin/env python3
"""
Generate Thesis Charts from Master CSV
Balana vs AuthZForce — XACML 3.0 Comparison
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Set publication-quality style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
plt.rcParams['figure.dpi'] = 300
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['legend.fontsize'] = 11
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['savefig.bbox'] = 'tight'
plt.rcParams['figure.figsize'] = (10, 6)

# Load master CSV
master_df = pd.read_csv("master_results_20260729_085526.csv")

# Filter for successful requests
master_df = master_df[master_df['status'] == 200]

# Create charts directory
chart_dir = "thesis_charts"
os.makedirs(chart_dir, exist_ok=True)

print("📊 Generating thesis charts...")

# --- 1. Calculate summaries ---
summary_1000 = master_df[master_df['concurrency'] == 1].groupby('engine').agg({
    'latency_ms': ['mean', 'min', 'max', 'std', lambda x: x.quantile(0.95), lambda x: x.quantile(0.99)]
}).reset_index()
summary_1000.columns = ['engine', 'mean', 'min', 'max', 'std', 'p95', 'p99']

concurrency_summary = master_df.groupby(['engine', 'concurrency']).agg({
    'latency_ms': ['mean', 'min', 'max', 'std', lambda x: x.quantile(0.95), lambda x: x.quantile(0.99)]
}).reset_index()
concurrency_summary.columns = ['engine', 'concurrency', 'mean', 'min', 'max', 'std', 'p95', 'p99']

# --- 2. Chart 1: Engine Comparison (Mean Latency) ---
print("  Chart 1: Engine Comparison...")
fig, ax = plt.subplots(figsize=(8, 6))
x = np.arange(len(summary_1000))
width = 0.6
colors = {'Balana': '#4CAF50', 'AuthZForce': '#2196F3'}
bars = ax.bar(x, summary_1000['mean'], width, 
              color=[colors[e] for e in summary_1000['engine']], 
              edgecolor='black', linewidth=0.5)
ax.set_ylabel('Mean Latency (ms)', fontsize=12)
ax.set_title('Balana vs AuthZForce: Mean Latency (1000 requests)', fontsize=14)
ax.set_xticks(x)
ax.set_xticklabels(summary_1000['engine'], fontsize=12)
ax.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, summary_1000['mean']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
            f'{val:.2f} ms', ha='center', va='bottom', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_1_engine_comparison.png', dpi=300, bbox_inches='tight')
plt.close()
print("    ✅ chart_1_engine_comparison.png")

# --- 3. Chart 2: Latency by Concurrency ---
print("  Chart 2: Latency by Concurrency...")
fig, ax = plt.subplots(figsize=(10, 6))
colors = {'Balana': '#4CAF50', 'AuthZForce': '#2196F3'}
for engine in ['Balana', 'AuthZForce']:
    data = concurrency_summary[concurrency_summary['engine'] == engine]
    ax.plot(data['concurrency'], data['mean'], marker='o', linewidth=2.5, markersize=10,
            label=f'{engine}', color=colors[engine])
ax.set_xlabel('Concurrency Level', fontsize=12)
ax.set_ylabel('Mean Latency (ms)', fontsize=12)
ax.set_title('Latency Scaling with Concurrency: Balana vs AuthZForce', fontsize=14)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
for engine in ['Balana', 'AuthZForce']:
    data = concurrency_summary[concurrency_summary['engine'] == engine]
    for _, row in data.iterrows():
        ax.annotate(f'{row["mean"]:.2f}ms', (row['concurrency'], row['mean']),
                   textcoords="offset points", xytext=(0, 10), ha='center', fontsize=9)
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_2_latency_by_concurrency.png', dpi=300, bbox_inches='tight')
plt.close()
print("    ✅ chart_2_latency_by_concurrency.png")

# --- 4. Chart 3: Throughput ---
# Calculate throughput from master data
throughput_data = []
for engine in ['Balana', 'AuthZForce']:
    for concurrency in [1, 10, 50, 200]:
        subset = master_df[(master_df['engine'] == engine) & (master_df['concurrency'] == concurrency)]
        if len(subset) > 0:
            total_time = subset['latency_ms'].max() / 1000  # convert to seconds
            throughput = len(subset) / total_time if total_time > 0 else 0
            throughput_data.append({'engine': engine, 'concurrency': concurrency, 'throughput': throughput})
throughput_df = pd.DataFrame(throughput_data)

print("  Chart 3: Throughput by Concurrency...")
fig, ax = plt.subplots(figsize=(10, 6))
for engine in ['Balana', 'AuthZForce']:
    data = throughput_df[throughput_df['engine'] == engine]
    ax.plot(data['concurrency'], data['throughput'], marker='s', linewidth=2.5, markersize=10,
            label=f'{engine}', color=colors[engine])
ax.set_xlabel('Concurrency Level', fontsize=12)
ax.set_ylabel('Throughput (requests/second)', fontsize=12)
ax.set_title('Throughput Scaling with Concurrency: Balana vs AuthZForce', fontsize=14)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
for engine in ['Balana', 'AuthZForce']:
    data = throughput_df[throughput_df['engine'] == engine]
    for _, row in data.iterrows():
        ax.annotate(f'{row["throughput"]:.0f} req/s', (row['concurrency'], row['throughput']),
                   textcoords="offset points", xytext=(0, 10), ha='center', fontsize=9)
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_3_throughput_by_concurrency.png', dpi=300, bbox_inches='tight')
plt.close()
print("    ✅ chart_3_throughput_by_concurrency.png")

# --- 5. Chart 4: P95 Latency ---
print("  Chart 4: P95 Tail Latency...")
fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(len(concurrency_summary[concurrency_summary['engine'] == 'Balana']))
width = 0.35
concurrency_levels = [1, 10, 50, 200]
balana_p95 = concurrency_summary[concurrency_summary['engine'] == 'Balana']['p95'].values
authzforce_p95 = concurrency_summary[concurrency_summary['engine'] == 'AuthZForce']['p95'].values
ax.bar(x - width/2, balana_p95, width, label='Balana', color='#4CAF50', edgecolor='black', linewidth=0.5)
ax.bar(x + width/2, authzforce_p95, width, label='AuthZForce', color='#2196F3', edgecolor='black', linewidth=0.5)
ax.set_xlabel('Concurrency Level', fontsize=12)
ax.set_ylabel('P95 Latency (ms)', fontsize=12)
ax.set_title('Tail Latency (P95) by Concurrency: Balana vs AuthZForce', fontsize=14)
ax.set_xticks(x)
ax.set_xticklabels(concurrency_levels)
ax.legend(fontsize=11)
ax.grid(axis='y', alpha=0.3)
for i, (b, a) in enumerate(zip(balana_p95, authzforce_p95)):
    ax.text(i - width/2, b + 0.5, f'{b:.1f}', ha='center', va='bottom', fontsize=9)
    ax.text(i + width/2, a + 0.5, f'{a:.1f}', ha='center', va='bottom', fontsize=9)
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_4_tail_latency_p95.png', dpi=300, bbox_inches='tight')
plt.close()
print("    ✅ chart_4_tail_latency_p95.png")

# --- 6. Chart 5: Resource Usage ---
print("  Chart 5: Resource Usage...")
resources = {
    'Engine': ['Balana', 'AuthZForce'],
    'CPU (%)': [7.50, 39.75],
    'Memory (MB)': [302, 438]
}
resource_df = pd.DataFrame(resources)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
bars1 = ax1.bar(resource_df['Engine'], resource_df['CPU (%)'], 
                color=['#4CAF50', '#2196F3'], edgecolor='black', linewidth=0.5)
ax1.set_ylabel('CPU Usage (%)', fontsize=12)
ax1.set_title('CPU Usage Comparison', fontsize=14)
ax1.grid(axis='y', alpha=0.3)
for bar, val in zip(bars1, resource_df['CPU (%)']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f'{val:.2f}%', ha='center', va='bottom', fontsize=11)
bars2 = ax2.bar(resource_df['Engine'], resource_df['Memory (MB)'], 
                color=['#4CAF50', '#2196F3'], edgecolor='black', linewidth=0.5)
ax2.set_ylabel('Memory Usage (MB)', fontsize=12)
ax2.set_title('Memory Usage Comparison', fontsize=14)
ax2.grid(axis='y', alpha=0.3)
for bar, val in zip(bars2, resource_df['Memory (MB)']):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
            f'{val:.0f} MB', ha='center', va='bottom', fontsize=11)
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_5_resource_usage.png', dpi=300, bbox_inches='tight')
plt.close()
print("    ✅ chart_5_resource_usage.png")

# --- 7. Summary Tables ---
print("\n" + "="*60)
print("📊 SUMMARY TABLES")
print("="*60)

print("\nTABLE 1: 1000-Request Latency Summary")
print("-"*60)
print(summary_1000[['engine', 'mean', 'p95', 'p99', 'min', 'max', 'std']].to_string(index=False))

print("\nTABLE 2: Concurrency Test Summary")
print("-"*60)
print(concurrency_summary[['engine', 'concurrency', 'mean', 'p95', 'std']].to_string(index=False))

print("\nTABLE 3: Resource Usage Summary")
print("-"*60)
print(resource_df.to_string(index=False))

print("\n" + "="*60)
print("✅ ALL CHARTS GENERATED!")
print(f"   Location: {chart_dir}/")
print("   - chart_1_engine_comparison.png")
print("   - chart_2_latency_by_concurrency.png")
print("   - chart_3_throughput_by_concurrency.png")
print("   - chart_4_tail_latency_p95.png")
print("   - chart_5_resource_usage.png")
print("="*60)

# Save summaries to CSV
summary_1000.to_csv("summary_1000_requests.csv", index=False)
concurrency_summary.to_csv("summary_concurrency.csv", index=False)
resource_df.to_csv("summary_resources.csv", index=False)
print("\n✅ Summary tables saved as CSV files:")
print("   - summary_1000_requests.csv")
print("   - summary_concurrency.csv")
print("   - summary_resources.csv")
