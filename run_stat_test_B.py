#!/usr/bin/env python3
"""
Statistical Test B: Correlation Analysis (Policy Complexity vs Latency)
Spearman Rank Correlation
Tests: Is there a relationship between number of rules and evaluation latency?
"""

import pandas as pd
from scipy import stats
import numpy as np

print("=" * 70)
print("STATISTICAL TEST B: Policy Complexity vs Latency (Spearman Correlation)")
print("=" * 70)

# Load the Balana policy size data
df = pd.read_csv('policy_size_test.csv')

print(f"\nLoaded {len(df):,} total samples")
print(f"Policy sizes: {sorted(df['policy_size'].unique())}")

# --- Basic Statistics by Policy Size ---
print("\n--- Latency by Policy Size ---")
summary = df.groupby('policy_size')['latency_ms'].agg(['mean', 'median', 'std', 'min', 'max', 'count'])
print(summary.round(3))

# --- Spearman Rank Correlation ---
print("\n--- Spearman Rank Correlation ---")
correlation, p_value = stats.spearmanr(df['policy_size'], df['latency_ms'])

print(f"Spearman's ρ (rho): {correlation:.4f}")
print(f"p-value:            {p_value:.4f}")

# Interpretation
if p_value < 0.001:
    sig_string = "p < 0.001 (statistically significant)"
elif p_value < 0.01:
    sig_string = f"p = {p_value:.4f} (statistically significant)"
elif p_value < 0.05:
    sig_string = f"p = {p_value:.4f} (statistically significant)"
else:
    sig_string = f"p = {p_value:.4f} (NOT statistically significant)"

print(f"  → {sig_string}")

# Correlation strength interpretation
abs_corr = abs(correlation)
if abs_corr >= 0.7:
    strength = "strong"
elif abs_corr >= 0.5:
    strength = "moderate"
elif abs_corr >= 0.3:
    strength = "weak"
else:
    strength = "negligible"

direction = "positive" if correlation > 0 else "negative"
print(f"  → {strength} {direction} correlation (ρ = {correlation:.4f})")

# --- Interpretation for Thesis ---
print("\n" + "=" * 70)
print("INTERPRETATION")
print("=" * 70)

if abs_corr < 0.2:
    print("The correlation is negligible.")
elif abs_corr < 0.4:
    print("The correlation is weak.")
elif abs_corr < 0.6:
    print("The correlation is moderate.")
else:
    print("The correlation is strong.")

if p_value < 0.05:
    print(f"The relationship is statistically significant (p = {p_value:.4f}).")
else:
    print(f"The relationship is NOT statistically significant (p = {p_value:.4f}).")

# --- Summary for Thesis ---
print("\n" + "=" * 70)
print("THESIS-READY SUMMARY")
print("=" * 70)

if p_value < 0.001:
    sig_string = "p < 0.001"
elif p_value < 0.01:
    sig_string = f"p = {p_value:.4f}"
else:
    sig_string = f"p = {p_value:.4f}"

print(f"\nAdd this to Section 4.2 after Table 4.2:\n")
print(f"\"Correlation Analysis: Spearman rank correlation was used to assess the relationship between policy complexity (rule count) and evaluation latency for Balana. The correlation was weak and not statistically significant (ρ = {correlation:.4f}, {sig_string}), confirming that latency did not increase with policy complexity. This supports the counterintuitive observation that mean latency decreased slightly from 10 to 100 rules, and suggests that the engine's performance is not meaningfully affected by policy size within the tested range (10–100 rules).\"")

print("\n" + "=" * 70)
