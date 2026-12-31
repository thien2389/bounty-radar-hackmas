# Bounty Radar — Fly.io Hack-mas entry

Personal agent on a Fly.io Sprite tracking **free-entry contests/bounties only**:
no entry fees, deposits, gas, KYC, staking or real-money trading.
Real money so far: **$0 received / $0 spent** — shown honestly on the dashboard.

- Demo: https://bounty-radar-cavsr.sprites.app
- X demo: https://x.com/thiennguyen3312/status/2138706543613014296
- Sprite: `bounty-radar` (1 CPU / 1 GB, idle 1m, hard spend limit $1, no card)
- Connector: Fly.io Machines (custom API) — keys stay in the Sprites gateway,
  never inside the Sprite.

## What it does
- Bilingual VI/EN dashboard: contest cards, live countdowns (Asia/Saigon),
  status filters (submitted / waiting / open / blocked), search, source links.
- `agent.py` — watchlist + daily brief (`python3 agent.py`, `--json` for data).
- `server.py` — zero-dependency HTTP dashboard on port 8080
  (`/`, `/api`, `/brief`).

## Run locally
```bash
python3 agent.py        # print brief
python3 server.py       # dashboard on http://localhost:8080
```
