import pandas as pd
import numpy as np

# Load the combined data
df = pd.read_csv('engine_comparison_all_runs.csv')

print("\n" + "="*70)
print("SUMMARY STATISTICS: OPA vs Balana (5 runs x 1000 iterations each)")
print("="*70)

# Group by engine
stats = df.groupby('engine')['latency_ms'].agg([
    ('Count', 'count'),
    ('Mean', 'mean'),
    ('Median', 'median'),
    ('Std Dev', 'std'),
    ('Min', 'min'),
    ('Max', 'max'),
    ('p95', lambda x: np.percentile(x, 95)),
    ('p99', lambda x: np.percentile(x, 99))
])

print(stats.round(3))
print("\n" + "="*70)

# Per-run summary
print("\nPER-RUN MEAN LATENCY:")
run_summary = df.groupby(['run', 'engine'])['latency_ms'].mean().unstack()
print(run_summary.round(3))

print("\nPER-RUN STD DEVIATION:")
run_std = df.groupby(['run', 'engine'])['latency_ms'].std().unstack()
print(run_std.round(3))

# Save summary to file
stats.to_csv('engine_comparison_summary.csv')
print("\nSummary saved to engine_comparison_summary.csv")
