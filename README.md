# Databricks Jobs Scanner - DBR 11.3 or Older

This Python script helps you identify all Databricks jobs running on Databricks Runtime (DBR) 11.3 or older across all your Databricks workspaces using the Databricks REST API.

## Features

- Scans all workspaces in your Databricks account (requires account admin permissions)
- Falls back to single workspace mode if account-level access is not available
- Handles both single-task and multi-task jobs
- Extracts and compares DBR versions from spark_version strings
- Saves detailed report in JSON format
- Prints human-readable summary to console
- Skips jobs using existing clusters (where DBR version can't be determined from job config)

## Prerequisites

1. Python 3.6 or later
2. Databricks personal access token (PAT) with appropriate permissions
3. For account-level scanning: Databricks account ID and account admin permissions
4. For single workspace scanning: Workspace URL

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the script without any arguments to scan for jobs running on DBR 11.3 or older:

```bash
python databricks_jobs_scanner.py
```

### Custom Maximum Version

To scan for jobs running on a different DBR version (e.g., DBR 10.4 or older):

```bash
python databricks_jobs_scanner.py --max-version 10.4
```

### Custom Output File

To specify a custom output file name:

```bash
python databricks_jobs_scanner.py --output my_report.json
```

### Environment Variable for Token

You can set the `DATABRICKS_TOKEN` environment variable to avoid typing it each time:

```bash
export DATABRICKS_TOKEN="your-personal-access-token"
python databricks_jobs_scanner.py
```

## How It Works

1. **Authentication**: The script first obtains your Databricks personal access token
2. **Workspace Discovery**: 
   - Tries to use account-level API to get all workspaces (requires account ID)
   - Falls back to single workspace mode if account API fails
3. **Job Scanning**: For each workspace, fetches all jobs using the Jobs List API
4. **DBR Version Check**: 
   - Extracts spark_version from job and task configurations
   - Parses DBR version from spark_version string
   - Identifies jobs running on DBR <= specified maximum version
5. **Report Generation**: 
   - Saves detailed JSON report with job information
   - Prints formatted summary to console

## Output Format

The JSON report (default: `old_jobs_report.json`) includes:

```json
[
  {
    "job_id": 123456,
    "name": "My Job Name",
    "spark_version": "11.3.x-scala2.12",
    "dbr_version": 11.3,
    "workspace_url": "https://adb-1234567890123456.7.azuredatabricks.net"
  },
  {
    "job_id": 789012,
    "name": "Multi-task Job",
    "task_name": "Process Data",
    "spark_version": "10.4.x-scala2.12",
    "dbr_version": 10.4,
    "workspace_url": "https://adb-1234567890123456.7.azuredatabricks.net"
  }
]
```

## Important Notes

- **Existing Clusters**: Jobs using existing clusters are skipped because the DBR version can't be determined from the job configuration alone
- **Account-level API**: The account-level API (to get all workspaces) may require specific permissions. If you encounter errors, try single workspace mode
- **Rate Limiting**: The script handles pagination but may be subject to API rate limits for very large numbers of jobs
- **Permissions**: The Databricks PAT must have at least "Can Manage" permissions on jobs to read their configurations

## Troubleshooting

### Common Issues

1. **Authentication Error**: Check that your personal access token is valid and has appropriate permissions
2. **Account API Failure**: Ensure you have account admin permissions and the correct account ID
3. **Workspace Access Error**: Verify that the workspace URL is correct and you have access to the workspace
4. **API Rate Limits**: If you have a large number of jobs, the script may hit rate limits. Add delays if needed.

## Contributing

Feel free to modify and extend this script to suit your needs. Possible improvements include:

- Adding support for existing clusters (by fetching cluster configurations)
- Including job run history information
- Adding more output formats (CSV, Excel, etc.)
- Adding retry logic for rate limiting
- Supporting different cloud providers (AWS, Azure, GCP)

## Pushing to GitHub

To push this project to your GitHub repository:

### Method 1: Using GitHub CLI (Recommended)

1. Install GitHub CLI from [cli.github.com](https://cli.github.com/)
2. Authenticate with GitHub:
   ```bash
   gh auth login
   ```
3. Run the push script:
   ```bash
   cd databricks-jobs-scanner
   ./push_to_github.sh
   ```

### Method 2: Manual Process

1. Create a new repository on GitHub.com
2. Remove the existing remote and add your new repository:
   ```bash
   cd databricks-jobs-scanner
   git remote remove origin
   git remote add origin https://github.com/your-username/databricks-jobs-scanner.git
   git branch -M main
   git push -u origin main
   ```

## License

This script is provided "as is" without warranty of any kind. Use at your own risk.
