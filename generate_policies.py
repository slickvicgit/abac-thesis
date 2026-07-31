#!/usr/bin/env python3
"""
Synthetic ABAC Policy Generator for Thesis Experiments
Based on methodology Section 3.3.4
"""

import json
import random
import os

# Define attribute categories (from NIST ABAC framework)
SUBJECT_ATTRS = ['role', 'department', 'clearance', 'location', 'employee_type']
RESOURCE_ATTRS = ['classification', 'owner', 'type', 'sensitivity']
ACTION_ATTRS = ['read', 'write', 'delete', 'execute']
ENVIRONMENT_ATTRS = ['time', 'network_zone', 'device_trust']

def generate_rule(rule_id, complexity):
    """Generate a single XACML-like rule with specified complexity"""
    # Number of conditions based on complexity level
    # (simplified for demonstration)
    rule = {
        "id": f"rule_{rule_id}",
        "effect": random.choice(["Permit", "Deny"]),
        "conditions": []
    }
    
    # Add random conditions
    num_conditions = random.randint(2, complexity)
    for i in range(num_conditions):
        attr_type = random.choice(SUBJECT_ATTRS + RESOURCE_ATTRS + ENVIRONMENT_ATTRS)
        rule["conditions"].append({
            "attribute": attr_type,
            "operator": random.choice(["==", "!=", "starts-with"]),
            "value": f"value_{random.randint(1, 10)}"
        })
    
    return rule

def generate_policy_set(num_rules, complexity=3):
    """Generate a policy set with a specific number of rules"""
    policy_set = {
        "name": f"PolicySet_{num_rules}_rules",
        "rules": []
    }
    
    for i in range(num_rules):
        policy_set["rules"].append(generate_rule(i, complexity))
    
    return policy_set

def main():
    """Generate policy sets for each experiment condition"""
    # Policy complexity levels from your methodology
    rule_counts = [10, 25, 50, 100]
    
    # Create output directory
    os.makedirs("policies", exist_ok=True)
    
    for count in rule_counts:
        # Generate policy set with appropriate complexity
        # (complexity scales with rule count)
        complexity = 2 + (count // 20)  # Simple scaling
        policy_set = generate_policy_set(count, complexity)
        
        # Save as JSON (can be converted to XACML later)
        output_file = f"policies/policy_{count}_rules.json"
        with open(output_file, 'w') as f:
            json.dump(policy_set, f, indent=2)
        
        print(f"Generated policy set with {count} rules: {output_file}")

if __name__ == "__main__":
    main()
