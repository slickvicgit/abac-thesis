#!/usr/bin/env python3
"""
Generate Boxplots for Balana and AuthZForce
For Chapter 4 — Figures 4.1 and 4.2
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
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

# Create charts directory if it doesn't exist
chart_dir = "thesis_charts"
os.makedirs(chart_dir, exist_ok=True)

print("📊 Loading data...")

# Load Balana results
balana_df = pd.read_csv("balana_results_20260729_075905.csv")
balana_df['engine'] = 'Balana'

# Load AuthZForce results
authzforce_df = pd.read_csv("authzforce_results_20260729_075826.csv")
authzforce_df['engine'] = 'AuthZForce'

print(f"  Balana: {len(balana_df)} rows")
print(f"  AuthZForce: {len(authzforce_df)} rows")

# --- Figure 4.1: Balana Boxplot ---
print("\n📊 Generating Figure 4.1: Balana Boxplot...")

fig, ax = plt.subplots(figsize=(10, 6))
box = ax.boxplot(balana_df['latency_ms'], 
                 patch_artist=True,
                 boxprops=dict(facecolor='#4CAF50', color='black', linewidth=1.5),
                 whiskerprops=dict(color='black', linewidth=1.5),
                 capprops=dict(color='black', linewidth=1.5),
                 medianprops=dict(color='red', linewidth=2),
                 flierprops=dict(marker='o', markerfacecolor='#4CAF50', markersize=6))

ax.set_ylabel('Latency (ms)', fontsize=12)
ax.set_title('Balana Policy Evaluation Latency Distribution (1000 requests)', fontsize=14)
ax.set_xticklabels(['Balana'], fontsize=12)
ax.grid(axis='y', alpha=0.3)

# Add statistics annotation
mean_val = balana_df['latency_ms'].mean()
median_val = balana_df['latency_ms'].median()
p95_val = balana_df['latency_ms'].quantile(0.95)

stats_text = f'Mean: {mean_val:.2f} ms\nMedian: {median_val:.2f} ms\nP95: {p95_val:.2f} ms'
ax.text(0.05, 0.95, stats_text, transform=ax.transAxes, 
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
        fontsize=10)

plt.tight_layout()
plt.savefig(f'{chart_dir}/figure_4.1_balana_boxplot.png', dpi=300, bbox_inches='tight')
plt.close()
print("  ✅ Figure 4.1 saved: thesis_charts/figure_4.1_balana_boxplot.png")

# --- Figure 4.2: AuthZForce Boxplot ---
print("\n📊 Generating Figure 4.2: AuthZForce Boxplot...")

fig, ax = plt.subplots(figsize=(10, 6))
box = ax.boxplot(authzforce_df['latency_ms'], 
                 patch_artist=True,
                 boxprops=dict(facecolor='#2196F3', color='black', linewidth=1.5),
                 whiskerprops=dict(color='black', linewidth=1.5),
                 capprops=dict(color='black', linewidth=1.5),
                 medianprops=dict(color='red', linewidth=2),
                 flierprops=dict(marker='o', markerfacecolor='#2196F3', markersize=6))

ax.set_ylabel('Latency (ms)', fontsize=12)
ax.set_title('AuthZForce Policy Evaluation Latency Distribution (1000 requests)', fontsize=14)
ax.set_xticklabels(['AuthZForce'], fontsize=12)
ax.grid(axis='y', alpha=0.3)

# Add statistics annotation
mean_val = authzforce_df['latency_ms'].mean()
median_val = authzforce_df['latency_ms'].median()
p95_val = authzforce_df['latency_ms'].quantile(0.95)

stats_text = f'Mean: {mean_val:.2f} ms\nMedian: {median_val:.2f} ms\nP95: {p95_val:.2f} ms'
ax.text(0.05, 0.95, stats_text, transform=ax.transAxes, 
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
        fontsize=10)

plt.tight_layout()
plt.savefig(f'{chart_dir}/figure_4.2_authzforce_boxplot.png', dpi=300, bbox_inches='tight')
plt.close()
print("  ✅ Figure 4.2 saved: thesis_charts/figure_4.2_authzforce_boxplot.png")

# --- Summary ---
print("\n" + "="*60)
print("📊 BOXPLOTS GENERATED SUCCESSFULLY!")
print("="*60)
print("\nFigure 4.1: Balana Boxplot")
print(f"  Mean: {balana_df['latency_ms'].mean():.2f} ms")
print(f"  Median: {balana_df['latency_ms'].median():.2f} ms")
print(f"  P95: {balana_df['latency_ms'].quantile(0.95):.2f} ms")
print(f"  Std: {balana_df['latency_ms'].std():.2f} ms")
print(f"  N: {len(balana_df)}")
print("\nFigure 4.2: AuthZForce Boxplot")
print(f"  Mean: {authzforce_df['latency_ms'].mean():.2f} ms")
print(f"  Median: {authzforce_df['latency_ms'].median():.2f} ms")
print(f"  P95: {authzforce_df['latency_ms'].quantile(0.95):.2f} ms")
print(f"  Std: {authzforce_df['latency_ms'].std():.2f} ms")
print(f"  N: {len(authzforce_df)}")
print("\n" + "="*60)
print("✅ Files saved to: thesis_charts/")
print("   - figure_4.1_balana_boxplot.png")
print("   - figure_4.2_authzforce_boxplot.png")
print("="*60)
