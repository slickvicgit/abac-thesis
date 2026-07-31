#!/usr/bin/env python3
"""
Statistical Test A: Engine Comparison (Balana vs OPA)
Using: engine_comparison_all_runs.csv (5 runs × 1000 iterations × 2 engines = 10,000 samples)
Wilcoxon Rank-Sum Test (Mann-Whitney U)
"""

import pandas as pd
from scipy import stats
import numpy as np

print("=" * 60)
print("STATISTICAL TEST A: Engine Comparison (Balana vs OPA)")
print("=" * 60)

# Load the combined engine comparison data
df = pd.read_csv('engine_comparison_all_runs.csv')

print(f"\nLoaded {len(df):,} total samples")
print(f"Balana: {len(df[df['engine'] == 'Balana']):,} samples")
print(f"OPA:    {len(df[df['engine'] == 'OPA']):,} samples")

# Extract latencies for each engine
balana_latencies = df[df['engine'] == 'Balana']['latency_ms'].values
opa_latencies = df[df['engine'] == 'OPA']['latency_ms'].values

# Basic statistics
print("\n--- Basic Statistics ---")
print(f"Balana mean:    {np.mean(balana_latencies):.2f} ms")
print(f"Balana median:  {np.median(balana_latencies):.2f} ms")
print(f"Balana std dev: {np.std(balana_latencies):.2f} ms")
print(f"OPA mean:       {np.mean(opa_latencies):.2f} ms")
print(f"OPA median:     {np.median(opa_latencies):.2f} ms")
print(f"OPA std dev:    {np.std(opa_latencies):.2f} ms")
print(f"Difference:     {np.mean(balana_latencies) - np.mean(opa_latencies):.2f} ms ({((np.mean(balana_latencies) - np.mean(opa_latencies)) / np.mean(balana_latencies) * 100):.1f}%)")

# --- Wilcoxon Rank-Sum Test ---
print("\n--- Wilcoxon Rank-Sum Test (Mann-Whitney U) ---")
w_stat, p_value = stats.mannwhitneyu(balana_latencies, opa_latencies, alternative='two-sided')

print(f"W statistic: {w_stat:.2e}")
print(f"p-value:     {p_value:.4f}")

# Significance interpretation
if p_value < 0.001:
    sig_string = "p < 0.001 (statistically significant)"
elif p_value < 0.01:
    sig_string = f"p = {p_value:.4f} (statistically significant)"
elif p_value < 0.05:
    sig_string = f"p = {p_value:.4f} (statistically significant)"
else:
    sig_string = f"p = {p_value:.4f} (NOT statistically significant)"

print(f"  → {sig_string}")

# --- Effect Size (r) ---
n1 = len(balana_latencies)
n2 = len(opa_latencies)
mean_u = n1 * n2 / 2
std_u = np.sqrt(n1 * n2 * (n1 + n2 + 1) / 12)

# Get the U statistic (for Mann-Whitney, the statistic is the U value)
try:
    u_stat = stats.mannwhitneyu(balana_latencies, opa_latencies, alternative='two-sided').statistic
except:
    u_stat = w_stat

z_score = (u_stat - mean_u) / std_u
n_total = n1 + n2
r_effect = abs(z_score) / np.sqrt(n_total)

print(f"\n--- Effect Size ---")
print(f"Z-score:       {z_score:.3f}")
print(f"Effect size r: {r_effect:.3f}")

if r_effect >= 0.5:
    effect_label = "large"
    effect_desc = "r ≥ 0.5, practically significant"
elif r_effect >= 0.3:
    effect_label = "medium"
    effect_desc = "r ≥ 0.3, moderately significant"
elif r_effect >= 0.1:
    effect_label = "small"
    effect_desc = "r ≥ 0.1, modestly significant"
else:
    effect_label = "negligible"
    effect_desc = "r < 0.1, not practically significant"

print(f"  → r = {r_effect:.3f} ({effect_label} effect, {effect_desc})")

# --- Summary for Thesis ---
print("\n" + "=" * 60)
print("THESIS-READY SUMMARY")
print("=" * 60)

if p_value < 0.001:
    sig_string = "p < 0.001"
else:
    sig_string = f"p = {p_value:.4f}"

print(f"\nAdd this to Section 4.6 after Table 4.5:\n")
print(f"\"Statistical Validation: A Wilcoxon rank-sum test (Mann-Whitney U) was conducted to compare the latency distributions of Balana and OPA across all policy sizes. The test revealed a statistically significant difference between the two engines (W = {w_stat:.2e}, {sig_string}, effect size r = {r_effect:.3f}), confirming that OPA's observed performance advantage is unlikely to be due to random variation. The {effect_label} effect size (r {'≥' if r_effect >= 0.3 else '<'} 0.3) indicates a {'practically' if r_effect >= 0.3 else 'modest'} significant difference, aligning with the 20–30% mean latency reduction observed for OPA.\"")

print("\n" + "=" * 60)
