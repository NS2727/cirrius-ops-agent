#!/usr/bin/env python3
"""
Harvest Budget Aggregator — Multi-Engagement Weekly Status Report.

Queries Harvest API v2 for project budget and time entry data.
Accepts project IDs as arguments so it works for any engagement.

Usage:
    python3 harvest_budget.py --week-of 2026-04-04 --projects 47648596,47630295
    python3 harvest_budget.py --week-of 2026-04-04 --projects 46768935 --output /tmp/acme_harvest.json

Environment:
    Credentials are loaded in this order:
    1. 1Password via `op read op://Cirrius Agent Services/Harvest/{field}`
       (requires `op` CLI on PATH and desktop app integration enabled)
    2. Fallback: HARVEST_API_TOKEN / HARVEST_ACCOUNT_ID environment variables
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timedelta

API_BASE = "https://api.harvestapp.com/v2"
# Fallback project start date when Harvest returns no starts_on for a project.
# Represents the earliest fiscal period we track; update when rolling to a new year.
DEFAULT_FISCAL_YEAR_START = "2026-01-01"


def _get_credential(env_key: str, op_field: str) -> str | None:
    if shutil.which("op"):
        try:
            return subprocess.run(
                ["op", "read", f"op://Cirrius Agent Services/Harvest/{op_field}"],
                capture_output=True, text=True, check=True, timeout=10,
            ).stdout.strip()
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            print(f"WARNING: op read failed for {op_field} ({e}); falling back to env var", file=sys.stderr)
    return os.environ.get(env_key)


def get_env():
    token = _get_credential("HARVEST_API_TOKEN", "api_token")
    account_id = _get_credential("HARVEST_ACCOUNT_ID", "account_id")
    if not token or not account_id:
        print("ERROR: Harvest credentials not found via 1Password or environment", file=sys.stderr)
        sys.exit(1)
    return token, account_id


def api_get(endpoint, token, account_id, params=None, retries=3):
    url = f"{API_BASE}{endpoint}"
    if params:
        query = "&".join(f"{k}={v}" for k, v in params.items())
        url = f"{url}?{query}"

    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Harvest-Account-Id", account_id)
    req.add_header("User-Agent", "CirriusOpsAgent-WeeklyStatusReport")

    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                # Rate limited — back off and retry
                wait = 2 ** (attempt + 1)
                print(f"Rate limited on {endpoint}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            if e.code >= 500 and attempt < retries - 1:
                wait = 2 ** attempt
                print(f"Server error {e.code} on {endpoint}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            body = e.read().decode() if e.fp else ""
            print(f"ERROR: Harvest API {e.code} on {endpoint}: {body}", file=sys.stderr)
            sys.exit(1)
        except (urllib.error.URLError, OSError) as e:
            if attempt < retries - 1:
                wait = 2 ** attempt
                print(f"Network error on {endpoint}: {e}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            print(f"ERROR: Network failure on {endpoint} after {retries} attempts: {e}", file=sys.stderr)
            sys.exit(1)


def get_project_details(project_id, token, account_id):
    data = api_get(f"/projects/{project_id}", token, account_id)
    return {
        "id": data["id"],
        "name": data["name"],
        "budget_hours": data.get("budget"),
        "budget_is_monthly": data.get("budget_is_monthly", False),
        "starts_on": data.get("starts_on"),
        "ends_on": data.get("ends_on"),
        "over_budget_pct": data.get("over_budget_notification_percentage"),
    }


def get_time_entries(project_id, from_date, to_date, token, account_id):
    """Fetch all time entries for a project in a date range, handling pagination."""
    entries = []
    page = 1
    while True:
        params = {
            "project_id": project_id,
            "from": from_date,
            "to": to_date,
            "per_page": 100,
            "page": page,
        }
        data = api_get("/time_entries", token, account_id, params)
        entries.extend(data.get("time_entries", []))
        total_pages = data.get("total_pages", 1)
        if page >= total_pages:
            break
        page += 1
    return entries


def aggregate_entries(entries):
    """Aggregate time entries by task and person.
    by_person tracks billable hours only — non-billable write-offs and rework
    should not appear against team members in client-facing charts.
    """
    by_task = {}
    by_person = {}
    total_hours = 0.0
    billable_hours = 0.0

    for entry in entries:
        hours = entry.get("hours", 0)
        total_hours += hours

        task_name = entry.get("task", {}).get("name", "Unknown")
        if task_name not in by_task:
            by_task[task_name] = {"hours": 0.0, "billable": entry.get("billable", False)}
        by_task[task_name]["hours"] += hours

        if entry.get("billable", False):
            billable_hours += hours

            # Only accumulate billable hours per person
            user = entry.get("user", {})
            person_name = (
                user.get("name")
                or f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
                or "Unknown"
            )
            if person_name not in by_person:
                by_person[person_name] = 0.0
            by_person[person_name] += hours

    return {
        "total_hours": round(total_hours, 2),
        "billable_hours": round(billable_hours, 2),
        "by_task": [
            {"task": k, "hours": round(v["hours"], 2), "billable": v["billable"]}
            for k, v in sorted(by_task.items(), key=lambda x: -x[1]["hours"])
        ],
        "by_person": [
            {"name": k, "hours": round(v, 2)}
            for k, v in sorted(by_person.items(), key=lambda x: -x[1])
        ],
    }


def compute_week_range(reference_date):
    """Compute Monday-Friday of the week containing reference_date."""
    d = datetime.strptime(reference_date, "%Y-%m-%d")
    monday = d - timedelta(days=d.weekday())
    friday = monday + timedelta(days=4)
    return monday.strftime("%Y-%m-%d"), friday.strftime("%Y-%m-%d")


def main():
    parser = argparse.ArgumentParser(description="Harvest budget aggregator for weekly status reports")
    parser.add_argument(
        "--week-of",
        required=True,
        help="Any date in the reporting week (YYYY-MM-DD). Week is computed as Mon-Fri.",
    )
    parser.add_argument(
        "--projects",
        required=True,
        help="Comma-separated Harvest project IDs (e.g., 47648596,47630295).",
    )
    parser.add_argument(
        "--output",
        default="/tmp/harvest_budget_data.json",
        help="Output JSON path (default: /tmp/harvest_budget_data.json).",
    )
    args = parser.parse_args()

    project_ids = [int(pid.strip()) for pid in args.projects.split(",")]

    token, account_id = get_env()
    week_start, week_end = compute_week_range(args.week_of)

    report = {
        "report_date": args.week_of,
        "week_start": week_start,
        "week_end": week_end,
        "projects": [],
        "combined": {},
    }

    total_budget = 0.0
    total_consumed = 0.0
    total_this_week = 0.0

    for pid in project_ids:
        # Get project details
        details = get_project_details(pid, token, account_id)
        budget = details["budget_hours"] or 0
        is_monthly = details["budget_is_monthly"]

        # Determine budget period for "consumed" calculation
        # Monthly budgets: consumed = current month only (1st of month through report date)
        # Project budgets: consumed = project start through report date
        if is_monthly:
            ref = datetime.strptime(args.week_of, "%Y-%m-%d")
            budget_period_start = ref.replace(day=1).strftime("%Y-%m-%d")
            budget_label = ref.strftime("%B %Y")  # e.g., "March 2026"
        else:
            project_start = details["starts_on"] or DEFAULT_FISCAL_YEAR_START
            budget_period_start = min(project_start, week_start)
            budget_label = "to date"

        cumulative_entries = get_time_entries(
            pid, budget_period_start, week_end, token, account_id
        )
        cumulative = aggregate_entries(cumulative_entries)

        # Get this week's time entries
        week_entries = get_time_entries(pid, week_start, week_end, token, account_id)
        week = aggregate_entries(week_entries)

        # Use billable hours only for budget consumption — non-billable (write-offs,
        # learning, rework) should not count against the client's contracted budget.
        consumed = cumulative["billable_hours"]
        remaining = round(max(budget - consumed, 0), 2)
        pct = round((consumed / budget * 100) if budget > 0 else 0, 1)

        project_data = {
            "id": pid,
            "name": details["name"],
            "budget_hours": budget,
            "budget_is_monthly": is_monthly,
            "budget_period": budget_label,
            "budget_period_start": budget_period_start,
            "starts_on": details["starts_on"],
            "ends_on": details["ends_on"],
            "hours_consumed": consumed,
            "hours_remaining": remaining,
            "percent_consumed": pct,
            "hours_this_week": week["billable_hours"],
            "billable_this_week": week["billable_hours"],
            "by_task_period": cumulative["by_task"],
            "by_task_this_week": week["by_task"],
            "by_person_this_week": week["by_person"],
        }
        report["projects"].append(project_data)

        total_budget += budget
        total_consumed += consumed  # billable only
        total_this_week += week["total_hours"]

    total_remaining = round(max(total_budget - total_consumed, 0), 2)
    total_pct = round((total_consumed / total_budget * 100) if total_budget > 0 else 0, 1)

    report["combined"] = {
        "total_budget": total_budget,
        "total_consumed": round(total_consumed, 2),
        "total_remaining": total_remaining,
        "percent_consumed": total_pct,
        "total_this_week": round(total_this_week, 2),
    }

    with open(args.output, "w") as f:
        json.dump(report, f, indent=2)

    print(f"✓ {args.output} ({len(report['projects'])} projects, week {week_start} to {week_end})")


if __name__ == "__main__":
    main()
