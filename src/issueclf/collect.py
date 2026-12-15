"""
GitHub Issue Collector

Fetches issues from GitHub REST API for specified repositories.
Handles pagination, rate limiting, and filters out pull requests.
Stores raw JSONL with standardized schema.

Usage:
    python -m src.issueclf.collect --repos rust-lang/rust,kubernetes/kubernetes
"""

import json
import os
import re
import time
import argparse
from pathlib import Path
from typing import Dict, List, Optional

import requests

# GitHub API constants
GITHUB_API_URL = "https://api.github.com/repos/{owner}/issues"
DEFAULT_PER_PAGE = 100
MAX_ISSUES_PER_REPO = 5000  # Safety limit
RATE_LIMIT_DELAY = 1.0  # Seconds between requests
MAX_RETRIES = 3


def parse_args():
    parser = argparse.ArgumentParser(description="Collect GitHub issues for classification")
    parser.add_argument(
        "--repos",
        type=str,
        default="rust-lang/rust,kubernetes/kubernetes",
        help="Comma-separated list of owner/repo names to collect issues from",
    )
    parser.add_argument(
        "--token",
        type=str,
        default=os.environ.get("GITHUB_TOKEN"),
        help="GitHub personal access token (read-only scope acceptable)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/raw",
        help="Output directory for raw JSONL files",
    )
    parser.add_argument(
        "--max-issues",
        type=int,
        default=MAX_ISSUES_PER_REPO,
        help="Maximum issues to collect per repository",
    )
    parser.add_argument(
        "--since-days",
        type=int,
        default=None,
        help="Only collect issues created in the last N days (None = all)",
    )
    return parser.parse_args()


def fetch_issues_page(owner: str, repo: str, page: int, per_page: int, token: Optional[str]) -> List[Dict]:
    """Fetch a single page of issues from GitHub API."""
    url = GITHUB_API_URL.format(owner=owner, repo=repo)
    params = {
        "page": page,
        "per_page": per_page,
        "state": "all",  # Get all states, filter locally
        "sort": "created",
        "direction": "asc",
    }
    
    headers = {}
    if token:
        headers["Authorization"] = f"token {token}"
    
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=30)
            
            if response.status_code == 403:
                # Rate limited
                reset_time = int(response.headers.get("X-Rate-Limit-Reset", time.time() + 60))
                wait_seconds = max(reset_time - time.time(), 60)
                print(f"Rate limited. Waiting {wait_seconds:.0f} seconds...")
                time.sleep(wait_seconds)
                continue
            
            if response.status_code == 422:
                # Validation error (e.g., invalid state parameter)
                params.pop("state", None)
                response = requests.get(url, params=params, headers=headers, timeout=30)
            
            if response.status_code != 200:
                print(f"Error {response.status_code}: {response.text}")
                return []
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Request error (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
            time.sleep(2 ** attempt)  # Exponential backoff
    
    return []


def is_pull_request(issue: Dict) -> bool:
    """Check if an issue is actually a pull request."""
    return "pull_request" in issue


def extract_issue_data(issue: Dict) -> Dict:
    """Extract standardized fields from a GitHub issue."""
    # Get labels
    labels = issue.get("labels", [])
    label_names = [lbl.get("name", "") for lbl in labels] if isinstance(labels, list) else []
    
    # Get basic fields
    issue_data = {
        "number": issue.get("number", 0),
        "title": issue.get("title", ""),
        "body": issue.get("body") or "",
        "labels": label_names,
        "state": issue.get("state", ""),
        "created_at": issue.get("created_at", ""),
        "closed_at": issue.get("closed_at", ""),
        "comments": issue.get("comments", 0),
        "user": issue.get("user", {}).get("login", ""),
        "html_url": issue.get("html_url", ""),
    }
    
    # Filter out pull requests (the issues endpoint also returns PRs)
    if is_pull_request(issue):
        return None
    
    return issue_data


def collect_repo_issues(owner: str, repo: str, token: Optional[str], 
                        max_issues: int, output_dir: str, since_days: Optional[int] = None) -> int:
    """Collect issues for a single repository."""
    print(f"Collecting issues for {owner}/{repo}...")
    
    all_issues = []
    page = 1
    per_page = DEFAULT_PER_PAGE
    
    while True:
        issues = fetch_issues_page(owner, repo, page, per_page, token)
        
        if not issues:
            break
        
        for issue in issues:
            # Skip pull requests
            if is_pull_request(issue):
                continue
            
            issue_data = extract_issue_data(issue)
            if issue_data is None:
                continue
            
            # Filter by since_days if specified
            if since_days and issue_data["created_at"]:
                # Parse the created_at date
                try:
                    from datetime import datetime, timezone
                    created = datetime.fromisoformat(issue_data["created_at"].replace("Z", "+00:00"))
                    from datetime import timedelta
                    cutoff = datetime.now(timezone.utc) - timedelta(days=since_days)
                    if created < cutoff:
                        continue  # Skip issues older than cutoff
                except (ValueError, TypeError):
                    pass  # If date parsing fails, include the issue
            
            all_issues.append(issue_data)
        
        page += 1
        
        # Safety check - avoid infinite loops
        if page > 1000:  # GitHub API max pages
            print(f"Reached page limit (1000), stopping collection for {owner}/{repo}")
            break
        
        # Rate limiting
        time.sleep(RATE_LIMIT_DELAY)
    
    print(f"Collected {len(all_issues)} issues for {owner}/{repo}")
    
    # Write to JSONL file
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    safe_repo_name = re.sub(r'[^\w\-_.]', '_', f"{owner}__{repo}")
    output_file = output_path / f"{safe_repo_name}.jsonl"
    
    with open(output_file, "w", encoding="utf-8") as f:
        for issue_data in all_issues:
            f.write(json.dumps(issue_data, ensure_ascii=False) + "\n")
    
    print(f"Saved to {output_file}")
    return len(all_issues)


def main():
    args = parse_args()
    
    if not args.token:
        print("Warning: No GITHUB_TOKEN provided. API calls may be limited to 60/hr without auth token.")
    
    repos = [r.strip() for r in args.repos.split(",")]
    
    total_collected = 0
    for repo_spec in repos:
        if "/" not in repo_spec:
            print(f"Skipping invalid repo spec: {repo_spec}")
            continue
        
        owner, repo = repo_spec.split("/", 1)
        collected = collect_repo_issues(
            owner=owner,
            repo=repo,
            token=args.token,
            max_issues=args.max_issues,
            output_dir=args.output,
            since_days=args.since_days,
        )
        total_collected += collected
    
    print(f"\n{'='*50}")
    print(f"Collection complete. Total issues collected: {total_collected}")
    print(f"Files saved in: {args.output}/")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()