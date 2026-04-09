#!/bin/bash

# Script to help push the Databricks Jobs Scanner to GitHub

echo "Databricks Jobs Scanner - Push to GitHub"
echo "=========================================="
echo ""

# Check if gh CLI is available
if ! command -v gh &> /dev/null; then
    echo "Error: GitHub CLI (gh) is not installed"
    echo ""
    echo "To install GitHub CLI:"
    echo "- On macOS (Homebrew): brew install gh"
    echo "- On Windows: winget install GitHub.cli"
    echo "- On Linux: See https://cli.github.com/"
    echo ""
    echo "Alternatively, you can create the repository manually on GitHub.com"
    echo "and then push using git commands."
    exit 1
fi

# Check if we're in a git repository
if [ ! -d ".git" ]; then
    echo "Error: Not in a git repository. Please run from the project root."
    exit 1
fi

# Get repository name
REPO_NAME="databricks-jobs-scanner"

echo "This script will:"
echo "1. Check if you're authenticated with GitHub CLI"
echo "2. Create a new public repository named 'databricks-jobs-scanner'"
echo "3. Push the current code to the repository"
echo ""

read -p "Do you want to continue? (y/N): " -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Operation canceled."
    exit 1
fi

# Check authentication
echo "Checking GitHub authentication..."
if ! gh auth status &> /dev/null; then
    echo "Please authenticate with GitHub:"
    gh auth login
fi

# Create repository
echo "Creating repository '$REPO_NAME'..."
if gh repo create $REPO_NAME --public --description "Scan Databricks jobs running on DBR 11.3 or older" --homepage "https://github.com/rahulkishoreprasad/databricks-jobs-scanner" --source . --remote origin; then
    echo "✓ Repository created successfully"
else
    echo "✗ Failed to create repository. It may already exist."
    echo "Trying to push directly..."
fi

# Push to remote
echo "Pushing to remote repository..."
if git push -u origin main; then
    echo "✓ Code pushed successfully"
    echo ""
    echo "Repository URL: https://github.com/rahulkishoreprasad/databricks-jobs-scanner"
else
    echo "✗ Failed to push. Please check your permissions and repository configuration."
    exit 1
fi

echo ""
echo "=========================================="
echo "Success! The repository has been created and pushed to GitHub."