#!/usr/bin/env python3
"""
Generate Combined Master CSV and Thesis Charts
Balana vs AuthZForce — XACML 3.0 Comparison
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Set style for publication-quality figures
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
plt.rcParams['figure.dpi'] = 300
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['savefig.bbox'] = 'tight'

# --- Load Data ---

def load_latency_data(filepath, engine, concurrency=1):
    """Load a latency CSV and add engine/concurrency columns."""
    df = pd.read_csv(filepath)
    df['engine'] = engine
    df['concurrency'] = concurrency
    return df

def load_concurrency_data(filepath, engine):
    """Load a concurrency CSV and add engine column."""
    df = pd.read_csv(filepath)
    df['engine'] = engine
    # Extract concurrency from filename
    if 'concurrency_' in filepath:
        parts = filepath.split('_')
        for p in parts:
            if p.isdigit():
                df['concurrency'] = int(p)
                break
    return df

# --- 1. Load All Data ---

print("📊 Loading data...")

# Latency data (1000 requests each)
balana_1000 = load_latency_data("balana_results_20260729_075905.csv", "Balana", 1)
authzforce_1000 = load_latency_data("authzforce_results_20260729_075826.csv", "AuthZForce", 1)

# Concurrency data
concurrency_files = {
    "balana_1": "concurrency_balana_1_20260729_082300.csv",
    "balana_10": "concurrency_balana_10_20260729_082301.csv",
    "balana_50": "concurrency_balana_50_20260729_082301.csv",
    "balana_200": "concurrency_balana_200_20260729_082302.csv",
    "authzforce_1": "concurrency_authzforce_1_20260729_082239.csv",
    "authzforce_10": "concurrency_authzforce_10_20260729_082240.csv",
    "authzforce_50": "concurrency_authzforce_50_20260729_082240.csv",
    "authzforce_200": "concurrency_authzforce_200_20260729_082241.csv",
}

concurrency_dfs = []
for name, fname in concurrency_files.items():
    try:
        df = pd.read_csv(fname)
        # Extract engine and concurrency from filename
        if 'balana' in fname:
            engine = 'Balana'
        else:
            engine = 'AuthZForce'
        # Extract concurrency
        parts = fname.split('_')
        for p in parts:
            if p.isdigit():
                concurrency = int(p)
                break
        df['engine'] = engine
        df['concurrency'] = concurrency
        concurrency_dfs.append(df)
        print(f"  Loaded: {fname} ({len(df)} rows)")
    except Exception as e:
        print(f"  ⚠️ Could not load {fname}: {e}")

# Combine all data
all_latency = pd.concat([balana_1000, authzforce_1000], ignore_index=True)
all_concurrency = pd.concat(concurrency_dfs, ignore_index=True)

# --- 2. Calculate Summary Statistics ---

print("\n📊 Calculating summary statistics...")

def calc_summary(df, engine_label):
    """Calculate summary statistics for a given engine."""
    data = df[df['engine'] == engine_label]['latency_ms']
    sorted_data = data.sort_values()
    return {
        'engine': engine_label,
        'count': len(data),
        'mean': data.mean(),
        'median': data.median(),
        'min': data.min(),
        'max': data.max(),
        'p95': sorted_data.iloc[int(0.95 * len(sorted_data))],
        'p99': sorted_data.iloc[int(0.99 * len(sorted_data))],
        'std': data.std(),
    }

# Summary for 1000-request tests
summary_1000 = []
for engine in ['Balana', 'AuthZForce']:
    summary_1000.append(calc_summary(all_latency, engine))

summary_1000_df = pd.DataFrame(summary_1000)

# Concurrency summary
concurrency_summary = []
for engine in ['Balana', 'AuthZForce']:
    for concurrency in [1, 10, 50, 200]:
        data = all_concurrency[(all_concurrency['engine'] == engine) & 
                              (all_concurrency['concurrency'] == concurrency)]['latency_ms']
        if len(data) > 0:
            sorted_data = data.sort_values()
            concurrency_summary.append({
                'engine': engine,
                'concurrency': concurrency,
                'count': len(data),
                'mean': data.mean(),
                'median': data.median(),
                'min': data.min(),
                'max': data.max(),
                'p95': sorted_data.iloc[int(0.95 * len(sorted_data))],
                'p99': sorted_data.iloc[int(0.99 * len(sorted_data))],
                'std': data.std(),
                'throughput': len(data) / (data.max() / 1000)  # Approximate throughput
            })

concurrency_summary_df = pd.DataFrame(concurrency_summary)

# --- 3. Save Combined Master CSV ---

print("\n💾 Saving combined master CSV...")

# Combine all individual latency data
master_df = pd.concat([
    all_latency[['engine', 'concurrency', 'iteration', 'latency_ms', 'status', 'response_length']],
    all_concurrency[['engine', 'concurrency', 'id', 'latency_ms', 'status', 'response_length']]
], ignore_index=True)

# Rename id column to iteration for consistency
master_df = master_df.rename(columns={'id': 'iteration'})
master_df['iteration'] = master_df['iteration'].astype(str).str.replace('req-', '', regex=False)

master_filename = f"master_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
master_df.to_csv(master_filename, index=False)
print(f"✅ Master CSV saved: {master_filename}")
print(f"   Total rows: {len(master_df)}")

# --- 4. Generate Thesis Charts ---

print("\n📊 Generating thesis charts...")
chart_dir = "thesis_charts"
os.makedirs(chart_dir, exist_ok=True)

# Chart 1: Engine Comparison (Bar Chart)
print("  Chart 1: Engine Comparison...")
fig, ax = plt.subplots(figsize=(8, 6))
x = np.arange(len(summary_1000_df))
width = 0.6
bars = ax.bar(x, summary_1000_df['mean'], width, color=['#4CAF50', '#2196F3'], 
              edgecolor='black', linewidth=0.5)
ax.set_ylabel('Mean Latency (ms)', fontsize=12)
ax.set_title('Balana vs AuthZForce: Mean Latency (1000 requests)', fontsize=14)
ax.set_xticks(x)
ax.set_xticklabels(summary_1000_df['engine'], fontsize=12)
ax.grid(axis='y', alpha=0.3)

# Add value labels
for bar, val in zip(bars, summary_1000_df['mean']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
            f'{val:.2f} ms', ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_1_engine_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# Chart 2: Latency by Concurrency (Line Chart)
print("  Chart 2: Latency by Concurrency...")
fig, ax = plt.subplots(figsize=(10, 6))
for engine in ['Balana', 'AuthZForce']:
    data = concurrency_summary_df[concurrency_summary_df['engine'] == engine]
    ax.plot(data['concurrency'], data['mean'], marker='o', linewidth=2, markersize=8,
            label=f'{engine}', color='#4CAF50' if engine == 'Balana' else '#2196F3')
ax.set_xlabel('Concurrency Level', fontsize=12)
ax.set_ylabel('Mean Latency (ms)', fontsize=12)
ax.set_title('Latency Scaling with Concurrency: Balana vs AuthZForce', fontsize=14)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
# Add value labels
for engine in ['Balana', 'AuthZForce']:
    data = concurrency_summary_df[concurrency_summary_df['engine'] == engine]
    for _, row in data.iterrows():
        ax.annotate(f'{row["mean"]:.2f}ms', (row['concurrency'], row['mean']),
                   textcoords="offset points", xytext=(0, 10), ha='center', fontsize=9)
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_2_latency_by_concurrency.png', dpi=300, bbox_inches='tight')
plt.close()

# Chart 3: Throughput by Concurrency
print("  Chart 3: Throughput by Concurrency...")
fig, ax = plt.subplots(figsize=(10, 6))
for engine in ['Balana', 'AuthZForce']:
    data = concurrency_summary_df[concurrency_summary_df['engine'] == engine]
    ax.plot(data['concurrency'], data['throughput'], marker='s', linewidth=2, markersize=8,
            label=f'{engine}', color='#4CAF50' if engine == 'Balana' else '#2196F3')
ax.set_xlabel('Concurrency Level', fontsize=12)
ax.set_ylabel('Throughput (requests/second)', fontsize=12)
ax.set_title('Throughput Scaling with Concurrency: Balana vs AuthZForce', fontsize=14)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
# Add value labels
for engine in ['Balana', 'AuthZForce']:
    data = concurrency_summary_df[concurrency_summary_df['engine'] == engine]
    for _, row in data.iterrows():
        ax.annotate(f'{row["throughput"]:.0f} req/s', (row['concurrency'], row['throughput']),
                   textcoords="offset points", xytext=(0, 10), ha='center', fontsize=9)
plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_3_throughput_by_concurrency.png', dpi=300, bbox_inches='tight')
plt.close()

# Chart 4: Tail Latency (P95) by Concurrency
print("  Chart 4: Tail Latency (P95)...")
fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(len(concurrency_summary_df[concurrency_summary_df['engine'] == 'Balana']))
width = 0.35
concurrency_levels = [1, 10, 50, 200]

balana_p95 = concurrency_summary_df[concurrency_summary_df['engine'] == 'Balana']['p95'].values
authzforce_p95 = concurrency_summary_df[concurrency_summary_df['engine'] == 'AuthZForce']['p95'].values

ax.bar(x - width/2, balana_p95, width, label='Balana', color='#4CAF50', edgecolor='black', linewidth=0.5)
ax.bar(x + width/2, authzforce_p95, width, label='AuthZForce', color='#2196F3', edgecolor='black', linewidth=0.5)

ax.set_xlabel('Concurrency Level', fontsize=12)
ax.set_ylabel('P95 Latency (ms)', fontsize=12)
ax.set_title('Tail Latency (P95) by Concurrency: Balana vs AuthZForce', fontsize=14)
ax.set_xticks(x)
ax.set_xticklabels(concurrency_levels)
ax.legend(fontsize=11)
ax.grid(axis='y', alpha=0.3)

# Add value labels
for i, (b, a) in enumerate(zip(balana_p95, authzforce_p95)):
    ax.text(i - width/2, b + 0.5, f'{b:.1f}', ha='center', va='bottom', fontsize=9)
    ax.text(i + width/2, a + 0.5, f'{a:.1f}', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_4_tail_latency_p95.png', dpi=300, bbox_inches='tight')
plt.close()

# Chart 5: Resource Usage Comparison
print("  Chart 5: Resource Usage...")
# Resource data (from your summaries)
resources = {
    'Engine': ['Balana', 'AuthZForce'],
    'CPU (%)': [7.50, 39.75],
    'Memory (MB)': [302, 438]
}
resource_df = pd.DataFrame(resources)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# CPU
bars1 = ax1.bar(resource_df['Engine'], resource_df['CPU (%)'], color=['#4CAF50', '#2196F3'],
                edgecolor='black', linewidth=0.5)
ax1.set_ylabel('CPU Usage (%)', fontsize=12)
ax1.set_title('CPU Usage Comparison', fontsize=14)
ax1.grid(axis='y', alpha=0.3)
for bar, val in zip(bars1, resource_df['CPU (%)']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f'{val:.2f}%', ha='center', va='bottom', fontsize=11)

# Memory
bars2 = ax2.bar(resource_df['Engine'], resource_df['Memory (MB)'], color=['#4CAF50', '#2196F3'],
                edgecolor='black', linewidth=0.5)
ax2.set_ylabel('Memory Usage (MB)', fontsize=12)
ax2.set_title('Memory Usage Comparison', fontsize=14)
ax2.grid(axis='y', alpha=0.3)
for bar, val in zip(bars2, resource_df['Memory (MB)']):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
            f'{val:.0f} MB', ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.savefig(f'{chart_dir}/chart_5_resource_usage.png', dpi=300, bbox_inches='tight')
plt.close()

# --- 5. Summary Table for Thesis ---

print("\n📊 Summary Tables for Thesis:")

print("\n" + "="*60)
print("TABLE 1: 1000-Request Latency Summary")
print("="*60)
print(summary_1000_df[['engine', 'mean', 'p95', 'p99', 'min', 'max', 'std']].to_string(index=False))

print("\n" + "="*60)
print("TABLE 2: Concurrency Test Summary")
print("="*60)
print(concurrency_summary_df[['engine', 'concurrency', 'mean', 'p95', 'throughput']].to_string(index=False))

print("\n" + "="*60)
print("TABLE 3: Resource Usage Summary")
print("="*60)
print(resource_df.to_string(index=False))

print("\n" + "="*60)
print("✅ All charts saved to: thesis_charts/")
print("   - chart_1_engine_comparison.png")
print("   - chart_2_latency_by_concurrency.png")
print("   - chart_3_throughput_by_concurrency.png")
print("   - chart_4_tail_latency_p95.png")
print("   - chart_5_resource_usage.png")
print("="*60)

# Save summary tables to CSV for thesis
summary_1000_df.to_csv("summary_1000_requests.csv", index=False)
concurrency_summary_df.to_csv("summary_concurrency.csv", index=False)
resource_df.to_csv("summary_resources.csv", index=False)

print("\n✅ Summary tables saved as CSV files:")
print("   - summary_1000_requests.csv")
print("   - summary_concurrency.csv")
print("   - summary_resources.csv")
