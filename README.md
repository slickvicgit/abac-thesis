# ABAC Performance Evaluation — Reproduction Package

## Overview

This repository contains the complete source code, configuration files, and experimental scripts used in:

**"Performance Evaluation of Balana and AuthZForce Policy Engines for Attribute-Based Access Control in Enterprise Zero Trust Environments"**

**Author:** Victor Chen Guan Rong  
**Supervisor:** Prof. Ryan Suryanto  
**Institution:** Master in Computer Science (MTCS)

---

## Repository Structure
abac-thesis/
├── docker-compose.yml # Container deployment manifests
├── policies/ # XACML policy files
│ ├── policy_10_rules.xml
│ ├── policy_25_rules.xml
│ ├── policy_50_rules.xml
│ └── policy_100_rules.xml
├── request.xml # XACML request template
├── test_engine.py # Main test script
├── test_concurrency.py # Concurrency testing script
├── resource_monitor.py # Resource monitoring script
├── generate_boxplots.py # Figure generation script
├── merge_results.py # Data merging script
├── generate_thesis_charts.py # Chart generation script
└── requirements.txt # Python dependencies with versions
---

## Requirements

| **Tool** | **Version** |
|:---|:---|
| Docker | 29.6.1 or higher |
| Python | 3.14 or higher |
| pandas | latest |
| numpy | latest |
| matplotlib | latest |
| seaborn | latest |
| aiohttp | latest |
| asyncio | (standard library) |
| docker (Python) | latest |
| psutil | latest |

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd abac-thesis

## Install Python dependencies:
pip install -r requirements.txt

## Set up Docker containers:
docker-compose up -d

## Execution Sequence
## 1. Start Containers
docker-compose up -d

## 2. Load Policies
python load_policies.py

## 3. Run Engine Comparison Tests
python test_engine.py --engine balana
python test_engine.py --engine authzforce

## 4. Run Concurrency Tests
python test_concurrency.py --engine balana --workers 1 10 50 200
python test_concurrency.py --engine authzforce --workers 1 10 50 200

## 5. Merge Results
python merge_results.py

## 6. Generate Figures
python generate_thesis_charts.py

## Experimental Controls
Control	Value
Random seed	42
Warm-up requests	10-20 (depending on concurrency)
Requests per test	1,000
Concurrency levels	1, 10, 50, 200 workers
Policy sizes	10, 25, 50, 100 rules
Caching strategies	None, LRU, TTL
Hardware	AMD Ryzen 7 5800X3D, 64 GB RAM
Container limits	4 CPU cores, 8 GB RAM

## Expected Results
Test	Expected Outcome
Balana mean latency	~1.86-2.16 ms (depending on policy size)
AuthZForce mean latency	~1.49-1.52 ms
Balana throughput peak	~2,197 req/s at 50 workers
AuthZForce throughput	~3,663 req/s at 200 workers
TTL caching improvement	~34.7%

## Notes
All tests use synthetic policies based on the XACBench framework

Results may vary with different hardware configurations

Warm-up requests are excluded from all measurements

## License
This repository is provided for reproducibility purposes. Please cite the thesis if you use this code or data.

## Citation
@mastersthesis{chen2026abac,
  author    = {Victor Chen Guan Rong},
  title     = {Performance Evaluation of Balana and AuthZForce Policy Engines for Attribute-Based Access Control in Enterprise Zero Trust Environments},
  school    = {Master in Computer Science (MTCS)},
  year      = {2026},
  supervisor= {Prof. Ryan Suryanto}
}

## Contact
For questions or issues, please contact the author via the repository's issue tracker.
