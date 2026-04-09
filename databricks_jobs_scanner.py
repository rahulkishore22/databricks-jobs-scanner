import requests
import json
import argparse
from typing import List, Dict, Any

def get_databricks_token():
    """
    Get Databricks personal access token from environment variable or input
    """
    import os
    token = os.environ.get('DATABRICKS_TOKEN')
    if not token:
        token = input("Enter your Databricks personal access token: ").strip()
    return token

def get_workspaces(databricks_instance: str, token: str) -> List[Dict[str, Any]]:
    """
    Get list of all workspaces (if using a metastore or account-level API)
    Note: This may require account-level API access
    """
    try:
        # Try account-level API to get workspaces (requires account admin permissions)
        account_id = input("Enter your Databricks account ID (required for workspace list API): ").strip()
        url = f"https://accounts.cloud.databricks.com/api/2.0/accounts/{account_id}/workspaces"
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        workspaces = response.json().get("workspaces", [])
        print(f"Found {len(workspaces)} workspaces in account {account_id}")
        return workspaces
    except Exception as e:
        print(f"Error fetching workspaces: {e}")
        print("Falling back to single workspace mode")
        
        # If account-level API fails, use single workspace mode
        workspace_url = input("Enter your Databricks workspace URL (e.g., https://adb-1234567890123456.7.azuredatabricks.net): ").strip()
        return [{"workspace_url": workspace_url}]

def get_all_jobs(workspace_url: str, token: str) -> List[Dict[str, Any]]:
    """
    Get all jobs from a specific workspace
    """
    jobs = []
    page_token = None
    
    while True:
        url = f"{workspace_url}/api/2.1/jobs/list"
        params = {}
        if page_token:
            params["page_token"] = page_token
            
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            jobs.extend(data.get("jobs", []))
            
            page_token = data.get("next_page_token")
            if not page_token:
                break
                
        except Exception as e:
            print(f"Error fetching jobs from {workspace_url}: {e}")
            break
            
    print(f"Found {len(jobs)} jobs in workspace {workspace_url}")
    return jobs

def parse_dbr_version(version_str: str) -> float:
    """
    Parse DBR version string to float for comparison
    Handles formats like "11.3.x-scala2.12" or "10.4"
    """
    try:
        # Extract major.minor version
        if not version_str:
            return 0.0
            
        # Extract numeric version from string (handles formats like "11.3.x-scala2.12")
        import re
        match = re.search(r'(\d+\.\d+)', version_str)
        if match:
            return float(match.group(1))
        
        return 0.0
    except:
        return 0.0

def find_jobs_older_dbr(jobs: List[Dict[str, Any]], max_version: float = 11.3) -> List[Dict[str, Any]]:
    """
    Find jobs running on DBR version <= max_version
    """
    old_jobs = []
    
    for job in jobs:
        # Check job-level cluster configuration
        if "settings" in job:
            settings = job["settings"]
            
            # Check for existing cluster configuration
            if "existing_cluster_id" in settings:
                continue  # Skip existing clusters (can't determine DBR from job config)
            
            # Check for new cluster configuration
            if "new_cluster" in settings:
                new_cluster = settings["new_cluster"]
                if "spark_version" in new_cluster:
                    spark_version = new_cluster["spark_version"]
                    # Extract DBR version from spark version string
                    # Spark version format: "11.3.x-scala2.12" or similar
                    dbr_version = parse_dbr_version(spark_version.split(":")[-1] if ":" in spark_version else spark_version)
                    
                    if dbr_version <= max_version:
                        old_jobs.append({
                            "job_id": job.get("job_id"),
                            "name": job.get("settings", {}).get("name", "Unnamed Job"),
                            "spark_version": spark_version,
                            "dbr_version": dbr_version
                        })
            
            # Check for tasks with cluster configurations (for multi-task jobs)
            if "tasks" in settings:
                for task in settings["tasks"]:
                    if "existing_cluster_id" in task:
                        continue
                        
                    if "new_cluster" in task:
                        new_cluster = task["new_cluster"]
                        if "spark_version" in new_cluster:
                            spark_version = new_cluster["spark_version"]
                            dbr_version = parse_dbr_version(spark_version.split(":")[-1] if ":" in spark_version else spark_version)
                            
                            if dbr_version <= max_version:
                                old_jobs.append({
                                    "job_id": job.get("job_id"),
                                    "name": job.get("settings", {}).get("name", "Unnamed Job"),
                                    "task_name": task.get("task_key", "Unnamed Task"),
                                    "spark_version": spark_version,
                                    "dbr_version": dbr_version
                                })
    
    return old_jobs

def main():
    parser = argparse.ArgumentParser(description="Scan Databricks workspaces for jobs running on DBR 11.3 or older")
    parser.add_argument("--max-version", type=float, default=11.3, help="Maximum DBR version to include (default: 11.3)")
    parser.add_argument("--output", type=str, default="old_jobs_report.json", help="Output file name (default: old_jobs_report.json)")
    args = parser.parse_args()
    
    print("Databricks Jobs Scanner for DBR 11.3 or Older")
    print("=" * 50)
    
    # Get authentication
    token = get_databricks_token()
    
    # Get workspaces
    workspaces = get_workspaces(None, token)
    
    # Scan all workspaces
    all_old_jobs = []
    
    for workspace in workspaces:
        workspace_url = workspace.get("workspace_url") or f"https://adb-{workspace.get('workspace_id')}.{workspace.get('deployment_url_suffix')}"
        print(f"\nScanning workspace: {workspace_url}")
        
        # Get all jobs
        jobs = get_all_jobs(workspace_url, token)
        
        # Find jobs with older DBR versions
        old_jobs = find_jobs_older_dbr(jobs, args.max_version)
        
        for job in old_jobs:
            job["workspace_url"] = workspace_url
        
        all_old_jobs.extend(old_jobs)
    
    # Generate report
    print("\n" + "=" * 50)
    print(f"Total jobs found: {len(all_old_jobs)}")
    
    # Write to output file
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(all_old_jobs, f, indent=2)
    
    print(f"\nReport saved to: {args.output}")
    
    # Print summary
    print("\nSummary:")
    print("-" * 50)
    
    # Group by workspace
    workspace_jobs = {}
    for job in all_old_jobs:
        workspace_url = job["workspace_url"]
        if workspace_url not in workspace_jobs:
            workspace_jobs[workspace_url] = []
        workspace_jobs[workspace_url].append(job)
    
    for workspace_url, jobs in workspace_jobs.items():
        print(f"\nWorkspace: {workspace_url}")
        print(f"Jobs running on DBR {args.max_version} or older: {len(jobs)}")
        
        for job in jobs:
            task_info = f" (Task: {job['task_name']})" if "task_name" in job else ""
            print(f"  - {job['name']}{task_info} (Job ID: {job['job_id']})")
            print(f"    Spark Version: {job['spark_version']} (DBR {job['dbr_version']})")

if __name__ == "__main__":
    main()