#!/usr/bin/env python3
"""
Merge all Balana and AuthZForce results into master CSV
"""

import pandas as pd
import glob
import re
from datetime import datetime

print("="*60)
print("📊 MERGING ALL RESULTS")
print("="*60)

# Define files to merge
files_to_merge = [
    # Latency results (1000 requests)
    "balana_results_20260729_075905.csv",
    "authzforce_results_20260729_075826.csv",
    
    # Concurrency results - Balana
    "concurrency_balana_1_20260729_082300.csv",
    "concurrency_balana_10_20260729_082301.csv",
    "concurrency_balana_50_20260729_082301.csv",
    "concurrency_balana_200_20260729_082302.csv",
    
    # Concurrency results - AuthZForce
    "concurrency_authzforce_1_20260729_082239.csv",
    "concurrency_authzforce_10_20260729_082240.csv",
    "concurrency_authzforce_50_20260729_082240.csv",
    "concurrency_authzforce_200_20260729_082241.csv",
]

all_data = []

for f in files_to_merge:
    try:
        df = pd.read_csv(f)
        
        # Determine engine
        if "balana" in f:
            engine = "Balana"
        elif "authzforce" in f:
            engine = "AuthZForce"
        else:
            engine = "Unknown"
        
        # Determine concurrency
        if "concurrency" in f:
            # Extract number from filename
            numbers = re.findall(r'\d+', f)
            # Find the concurrency number (not the year)
            for n in numbers:
                if int(n) in [1, 10, 50, 200]:
                    concurrency = int(n)
                    break
        else:
            concurrency = 1
        
        # Handle column names
        if 'id' in df.columns:
            df = df.rename(columns={'id': 'iteration'})
        elif 'iteration' not in df.columns:
            df['iteration'] = range(1, len(df) + 1)
        
        # Add metadata columns
        df['engine'] = engine
        df['concurrency'] = concurrency
        
        # Keep only needed columns
        keep_cols = ['engine', 'concurrency', 'iteration', 'latency_ms', 'status', 'response_length']
        df = df[keep_cols]
        
        all_data.append(df)
        print(f"  ✅ Loaded: {f} ({len(df)} rows, {engine}, concurrency={concurrency})")
        
    except Exception as e:
        print(f"  ❌ Error loading {f}: {e}")

if all_data:
    # Combine all data
    master_df = pd.concat(all_data, ignore_index=True)
    
    # Clean iteration column
    master_df['iteration'] = master_df['iteration'].astype(str)
    master_df['iteration'] = master_df['iteration'].str.replace('req-', '', regex=False)
    
    # Summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    print(f"  Total rows: {len(master_df)}")
    print(f"  Engines: {master_df['engine'].unique().tolist()}")
    print(f"  Concurrency levels: {sorted(master_df['concurrency'].unique().tolist())}")
    
    # Save
    filename = f"master_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    master_df.to_csv(filename, index=False)
    print(f"\n✅ Master CSV saved: {filename}")
    
    # Quick stats
    print("\n" + "="*60)
    print("📊 QUICK STATS")
    print("="*60)
    for engine in ['Balana', 'AuthZForce']:
        engine_data = master_df[master_df['engine'] == engine]
        print(f"\n{engine}:")
        print(f"  Total requests: {len(engine_data)}")
        print(f"  Mean latency: {engine_data['latency_ms'].mean():.2f} ms")
        for c in sorted(master_df['concurrency'].unique().tolist()):
            subset = engine_data[engine_data['concurrency'] == c]
            if len(subset) > 0:
                print(f"    Concurrency {c}: {len(subset)} requests, {subset['latency_ms'].mean():.2f} ms")
else:
    print("❌ No files loaded!")
