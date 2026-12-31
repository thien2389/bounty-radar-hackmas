#!/usr/bin/env python3
"""Bounty Radar — personal agent for Fly.io Hack-mas 2026 (draft, built 2027-01-01).

Runs on a Sprite. Reads a local watchlist of free contests/bounties, computes
time left, and prints a short daily brief. The optional connector call is
isolated in fetch_connector_note(): on Sprites the service key stays in the
connector gateway, never in this process. Without a connector configured it
falls back to local data only — no keys, no network required for the demo.
"""
import json, os, sys
from datetime import datetime, timezone

WATCHLIST = [
    {"name": "Fly.io Hack-mas", "prize": "$2,500/$1,500/$1,000", "deadline_utc": "2027-01-02T08:00:00Z", "cost": "free plan"},
    {"name": "FairVenue Challenge #4", "prize": "$100 pool", "deadline_utc": "2027-01-04T00:00:00Z", "cost": "free, mock USDC"},
    {"name": "Zerliq Trend Scout", "prize": "150 USDC / 8", "deadline_utc": "2027-01-16T16:59:00Z", "cost": "free, no wallet"},
    {"name": "Speed Demon II", "prize": "$2,000 cash", "deadline_utc": "2027-02-01T15:00:00Z", "cost": "free"},
]

def hours_left(deadline_utc, now):
    dt = datetime.strptime(deadline_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (dt - now).total_seconds() / 3600

def fetch_connector_note():
    """Sprites connector hook: set SPRITES_CONNECTOR_URL in the connector
    config (key held by the gateway). Returns None when not configured."""
    url = os.environ.get("SPRITES_CONNECTOR_URL")
    if not url:
        return None
    import urllib.request
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.read().decode("utf-8", "replace")[:500]

def brief(now=None):
    now = now or datetime.now(timezone.utc)
    rows = sorted(WATCHLIST, key=lambda w: w["deadline_utc"])
    lines = [f"Bounty Radar brief — {now:%Y-%m-%d %H:%M} UTC", "Rule: free entry only; no deposit/gas/KYC/entry fee."]
    for w in rows:
        h = hours_left(w["deadline_utc"], now)
        status = f"{h:.1f}h left" if h >= 0 else "CLOSED"
        lines.append(f"- {w['name']}: {w['prize']} | {status} | {w['cost']}")
    note = fetch_connector_note()
    if note:
        lines.append(f"Connector note: {note}")
    return "\n".join(lines)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps({"watchlist": WATCHLIST}, indent=2))
    else:
        print(brief())
