#!/usr/bin/env python3
"""
Harvest Budget Fetcher — Pre-Read Skill.

Fetches a billable-hours-only budget snapshot for one or more Harvest projects,
including invoice data (all-time invoiced, outstanding invoices).

For managed services (monthly budget): reports the current month only.
For delivery projects (project budget): reports all-time consumption.
Only billable time entries are counted — non-billable hours are excluded.

Usage:
    python3 fetch_harvest_budget.py --project-id 47648596
    python3 fetch_harvest_budget.py --project-id 47648596 --date 2026-04-03
    python3 fetch_harvest_budget.py --project-ids 47648596,47630295 --output /tmp/budget.json
    python3 fetch_harvest_budget.py --project-id 46768935 --fallback --output /tmp/budget.json

Environment:
    Credentials are loaded in this order:
    1. 1Password via `op read op://Cirrius Agent Services/Harvest/{field}`
       (requires `op` CLI on PATH and desktop app integration enabled)
    2. Fallback: HARVEST_API_TOKEN / HARVEST_ACCOUNT_ID environment variables

Output JSON (single project):
    {
      "project_id": 47648596,
      "project_name": "Acme Corp - Managed Services (80) - 2026 H1",
      "engagement_type": "managed_services",
      "period_label": "April 2026",
      "hours_logged": 6.0,
      "hours_remaining": 74.0,
      "budget_hours": 80.0,
      "pct_remaining": 93,
      "pct_consumed": 7,
      "engagement_end": "2026-06-30",
      "weeks_remaining": 12,
      "all_time_invoiced": 16480.00,
      "total_outstanding": 4120.00,
      "outstanding_invoices": [
        {"number": "8112", "amount": 4120.00, "date": "2026-04-01", "state": "open"}
      ]
    }

Output JSON (multiple projects via --project-ids):
    {
      "projects": [ ...array of single-project objects... ],
      "combined": {
        "total_budget": 164.0,
        "total_consumed": 42.5,
        "total_remaining": 121.5,
        "percent_consumed": 25.9,
        "all_time_invoiced": 32960.00,
        "total_outstanding": 8240.00
      }
    }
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
from datetime import datetime

API_BASE = "https://api.harvestapp.com/v2"


def _pct(part: float, total: float) -> int:
    return round((part / total * 100) if total > 0 else 0)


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
    req.add_header("User-Agent", "CirriusOpsAgent-PreRead")

    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2 ** (attempt + 1))
                continue
            if e.code >= 500 and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            body = e.read().decode() if e.fp else ""
            raise RuntimeError(f"Harvest API {e.code} on {endpoint}: {body}")
        except (urllib.error.URLError, OSError) as e:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"Network failure on {endpoint}: {e}")


def get_time_entries(project_id, from_date, to_date, token, account_id):
    """Fetch all billable time entries for a project in a date range."""
    entries = []
    page = 1
    while True:
        params = {
            "project_id": project_id,
            "from": from_date,
            "to": to_date,
            "billable": "true",
            "per_page": 100,
            "page": page,
        }
        data = api_get("/time_entries", token, account_id, params)
        entries.extend(data.get("time_entries", []))
        if page >= data.get("total_pages", 1):
            break
        page += 1
    return entries


def get_invoices(client_id, token, account_id):
    """Fetch all invoices for a client. Returns (all_invoices, outstanding_invoices)."""
    all_invoices = []
    page = 1
    while True:
        params = {
            "client_id": client_id,
            "per_page": 100,
            "page": page,
        }
        data = api_get("/invoices", token, account_id, params)
        all_invoices.extend(data.get("invoices", []))
        if page >= data.get("total_pages", 1):
            break
        page += 1
    return all_invoices


def compute_invoice_data(invoices, project_id):
    """Filter invoices by project line items and compute totals."""
    all_time_invoiced = 0.0
    total_outstanding = 0.0
    outstanding_list = []

    for inv in invoices:
        # Check if this invoice has line items for our project
        project_amount = 0.0
        for item in inv.get("line_items", []):
            proj = item.get("project", {})
            if proj and proj.get("id") == project_id:
                project_amount += item.get("amount", 0.0)

        if project_amount == 0:
            continue

        all_time_invoiced += project_amount

        state = inv.get("state", "")
        if state in ("open", "draft", "sent"):
            total_outstanding += project_amount
            outstanding_list.append({
                "number": inv.get("number", ""),
                "amount": round(project_amount, 2),
                "date": inv.get("issue_date", inv.get("created_at", "")[:10]),
                "state": state,
            })

    return {
        "all_time_invoiced": round(all_time_invoiced, 2),
        "total_outstanding": round(total_outstanding, 2),
        "outstanding_invoices": sorted(outstanding_list, key=lambda x: x["date"], reverse=True),
    }


def weeks_remaining(end_date_str, ref_date_str):
    """Compute whole weeks remaining from ref_date to end_date."""
    if not end_date_str:
        return None
    try:
        end = datetime.strptime(end_date_str, "%Y-%m-%d")
        ref = datetime.strptime(ref_date_str, "%Y-%m-%d")
        return max(0, (end - ref).days // 7)
    except ValueError:
        return None


def fetch_single_project(project_id, ref_date, token, account_id):
    """Fetch budget + invoice data for a single project. May raise RuntimeError."""
    project = api_get(f"/projects/{project_id}", token, account_id)
    budget_hours = project.get("budget") or 0
    is_monthly = project.get("budget_is_monthly", False)
    ends_on = project.get("ends_on")
    starts_on = project.get("starts_on")
    project_name = project.get("name", "")
    client_id = project.get("client", {}).get("id")

    engagement_type = "managed_services" if is_monthly else "delivery_project"

    ref = datetime.strptime(ref_date, "%Y-%m-%d")
    if is_monthly:
        period_start = ref.replace(day=1).strftime("%Y-%m-%d")
        period_label = ref.strftime("%B %Y")
    else:
        period_start = starts_on or "2020-01-01"
        period_label = "to date"

    entries = get_time_entries(project_id, period_start, ref_date, token, account_id)
    hours_logged = round(sum(e.get("hours", 0) for e in entries), 2)
    hours_remaining = round(max(budget_hours - hours_logged, 0), 2)
    pct_remaining = _pct(hours_remaining, budget_hours)
    pct_consumed = _pct(hours_logged, budget_hours)

    result = {
        "project_id": project_id,
        "project_name": project_name,
        "engagement_type": engagement_type,
        "period_label": period_label,
        "hours_logged": hours_logged,
        "hours_remaining": hours_remaining,
        "budget_hours": budget_hours,
        "pct_remaining": pct_remaining,
        "pct_consumed": pct_consumed,
        "engagement_end": ends_on,
        "weeks_remaining": weeks_remaining(ends_on, ref_date),
    }

    # Fetch invoice data if we have a client ID
    if client_id:
        try:
            invoices = get_invoices(client_id, token, account_id)
            invoice_data = compute_invoice_data(invoices, project_id)
            result.update(invoice_data)
        except RuntimeError as e:
            print(f"WARNING: Invoice fetch failed for project {project_id}: {e}", file=sys.stderr)
            result["all_time_invoiced"] = None
            result["total_outstanding"] = None
            result["outstanding_invoices"] = []
    else:
        result["all_time_invoiced"] = None
        result["total_outstanding"] = None
        result["outstanding_invoices"] = []

    return result


def main():
    parser = argparse.ArgumentParser(description="Fetch Harvest budget snapshot for pre-read skill")
    parser.add_argument("--project-id", type=int,
                        help="Single Harvest project ID")
    parser.add_argument("--project-ids", type=str,
                        help="Comma-separated Harvest project IDs (for multi-project engagements)")
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"),
                        help="Reference date for budget calculation (YYYY-MM-DD, default: today)")
    parser.add_argument("--output", default="/tmp/harvest_budget.json",
                        help="Output JSON path (default: /tmp/harvest_budget.json)")
    parser.add_argument("--fallback", action="store_true",
                        help="On API failure, write partial JSON with error flag instead of exiting")
    args = parser.parse_args()

    # Resolve project IDs
    project_ids = []
    if args.project_ids:
        project_ids = [int(pid.strip()) for pid in args.project_ids.split(",") if pid.strip()]
    elif args.project_id:
        project_ids = [args.project_id]
    else:
        print("ERROR: Either --project-id or --project-ids is required", file=sys.stderr)
        sys.exit(1)

    token, account_id = get_env()
    multi = len(project_ids) > 1

    if multi:
        projects = []
        for pid in project_ids:
            try:
                result = fetch_single_project(pid, args.date, token, account_id)
                projects.append(result)
                print(
                    f"  ✓ {result['project_name']} | "
                    f"{result['hours_logged']}h / {result['hours_remaining']}h remaining "
                    f"({result['pct_remaining']}% left)"
                )
            except RuntimeError as e:
                if args.fallback:
                    projects.append({
                        "project_id": pid,
                        "error": str(e),
                        "fallback": True,
                    })
                    print(f"  ⚠ Project {pid}: {e} (fallback)", file=sys.stderr)
                else:
                    print(f"ERROR: {e}", file=sys.stderr)
                    sys.exit(1)

        valid = [p for p in projects if not p.get("fallback")]
        combined = {
            "total_budget": round(sum(p.get("budget_hours", 0) for p in valid), 2),
            "total_consumed": round(sum(p.get("hours_logged", 0) for p in valid), 2),
            "total_remaining": round(sum(p.get("hours_remaining", 0) for p in valid), 2),
            "all_time_invoiced": round(sum(p.get("all_time_invoiced", 0) or 0 for p in valid), 2),
            "total_outstanding": round(sum(p.get("total_outstanding", 0) or 0 for p in valid), 2),
        }
        total_budget = combined["total_budget"]
        combined["percent_consumed"] = round(
            (combined["total_consumed"] / total_budget * 100) if total_budget > 0 else 0
        )

        output = {"projects": projects, "combined": combined}
        with open(args.output, "w") as f:
            json.dump(output, f, indent=2)
        print(
            f"✓ {args.output} — {len(valid)} projects | "
            f"{combined['total_consumed']}h / {combined['total_remaining']}h remaining"
        )

    else:
        try:
            result = fetch_single_project(project_ids[0], args.date, token, account_id)
            with open(args.output, "w") as f:
                json.dump(result, f, indent=2)
            print(
                f"✓ {args.output} — {result['project_name']} | "
                f"{result['hours_logged']}h logged / {result['hours_remaining']}h remaining "
                f"({result['pct_remaining']}% left)"
            )
        except RuntimeError as e:
            if args.fallback:
                fallback_result = {
                    "project_id": project_ids[0],
                    "error": str(e),
                    "fallback": True,
                }
                with open(args.output, "w") as f:
                    json.dump(fallback_result, f, indent=2)
                print(f"⚠ {args.output} — fallback mode: {e}", file=sys.stderr)
            else:
                print(f"ERROR: {e}", file=sys.stderr)
                sys.exit(1)


if __name__ == "__main__":
    main()
