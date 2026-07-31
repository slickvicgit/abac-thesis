#!/usr/bin/env python3
"""
Load a policy with a specific number of rules into OPA.
"""

import json
import subprocess
import os

def generate_policy(num_rules):
    """Generate a Rego policy with a specific number of rules."""
    rules = []
    for i in range(num_rules):
        rules.append(f"""
rule_{i} = allow {{
    input.subject == "manager_{i}"
}}"""
        )
    
    policy = f"""package authz

default allow = false

allow {{
    input.subject == "manager"
    input.action == "read"
    input.resource == "doc123"
}}
"""
    
    # Add more rules for complexity
    for i in range(num_rules):
        policy += f"""
rule_{i} = allow {{
    input.subject == "manager"
    input.action == "read"
    input.resource == "doc123_{i}"
}}"""
    
    return policy

def load_policy(policy_content, filename="opa_policy.rego"):
    """Write policy to file."""
    with open(filename, "w") as f:
        f.write(policy_content)
    print(f"Policy written to {filename}")
    return filename

if __name__ == "__main__":
    for size in [10, 25, 50, 100]:
        policy = generate_policy(size)
        filename = f"opa_policy_{size}.rego"
        load_policy(policy, filename)
