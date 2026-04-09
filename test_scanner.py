#!/usr/bin/env python3
"""Test script to verify the core functionality of the Databricks Jobs Scanner"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from databricks_jobs_scanner import parse_dbr_version, find_jobs_older_dbr

def test_version_parsing():
    """Test DBR version parsing"""
    print("Testing DBR version parsing...")
    
    test_cases = [
        ("11.3.x-scala2.12", 11.3),
        ("10.4", 10.4),
        ("12.0.x-scala2.12", 12.0),
        ("9.1 LTS", 9.1),
        ("11.2.5", 11.2),
        ("", 0.0)
    ]
    
    all_passed = True
    
    for version_str, expected in test_cases:
        result = parse_dbr_version(version_str)
        if result == expected:
            print(f"✓ {version_str} -> {result}")
        else:
            print(f"✗ {version_str} -> {result} (expected: {expected})")
            all_passed = False
    
    return all_passed

def test_job_finding():
    """Test finding jobs with old DBR versions"""
    print("\nTesting job finding logic...")
    
    # Test data - jobs with various DBR versions
    test_jobs = [
        {
            "job_id": 1,
            "settings": {
                "name": "Job with DBR 11.3",
                "new_cluster": {
                    "spark_version": "11.3.x-scala2.12"
                }
            }
        },
        {
            "job_id": 2,
            "settings": {
                "name": "Job with DBR 10.4",
                "new_cluster": {
                    "spark_version": "10.4.x-scala2.12"
                }
            }
        },
        {
            "job_id": 3,
            "settings": {
                "name": "Job with DBR 12.0",
                "new_cluster": {
                    "spark_version": "12.0.x-scala2.12"
                }
            }
        },
        {
            "job_id": 4,
            "settings": {
                "name": "Multi-task job",
                "tasks": [
                    {
                        "task_key": "task1",
                        "new_cluster": {
                            "spark_version": "11.2.x-scala2.12"
                        }
                    },
                    {
                        "task_key": "task2",
                        "new_cluster": {
                            "spark_version": "12.1.x-scala2.12"
                        }
                    }
                ]
            }
        },
        {
            "job_id": 5,
            "settings": {
                "name": "Job with existing cluster",
                "existing_cluster_id": "cluster-12345"
            }
        }
    ]
    
    # Find jobs with DBR <= 11.3
    old_jobs = find_jobs_older_dbr(test_jobs, 11.3)
    
    print(f"Found {len(old_jobs)} jobs with DBR 11.3 or older")
    
    # Verify results
    expected_job_ids = [1, 2, 4]
    found_job_ids = [job['job_id'] for job in old_jobs]
    
    missing = set(expected_job_ids) - set(found_job_ids)
    extra = set(found_job_ids) - set(expected_job_ids)
    
    if missing:
        print(f"✗ Missing jobs: {missing}")
        return False
    if extra:
        print(f"✗ Extra jobs: {extra}")
        return False
    
    print("✓ All expected jobs found")
    for job in old_jobs:
        task_info = f" (Task: {job['task_name']})" if "task_name" in job else ""
        print(f"  - {job['name']}{task_info} (DBR {job['dbr_version']})")
    
    return True

def main():
    print("=" * 50)
    print("Testing Databricks Jobs Scanner")
    print("=" * 50)
    
    version_test = test_version_parsing()
    job_test = test_job_finding()
    
    print("\n" + "=" * 50)
    if version_test and job_test:
        print("✅ All tests passed!")
        print("\nThe scanner is working correctly.")
        print("To use it, run: python3 databricks_jobs_scanner.py")
    else:
        print("❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()