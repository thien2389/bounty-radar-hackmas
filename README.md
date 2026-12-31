# Bounty Radar — Fly.io Hack-mas entry

A public free-contest checker running on a Fly.io Sprite. Visitors first create a **demo account** (stored only in their own browser,
password hashed; never use a real/X password), then enter
a **public X handle** and pick a project/requirement (post with tag, follow,
repost, quote, reply) to get a verification checklist built from public
X search links.

**Privacy:** public information only. The app never asks for a password,
API key, cookie or token. The handle is stored only in the visitor's own
browser (localStorage), never sent to a server.

- Demo: https://bounty-radar-cavsr.sprites.app
- Sprite: `bounty-radar` (1 CPU / 1 GB, idle 1m, hard spend limit $1, no card)
- Connector: Fly.io Machines (custom API) — keys stay in the Sprites gateway,
  never inside the Sprite.

## What it does
- Bilingual VI/EN dashboard: sample public contest cards, live countdowns
  (Asia/Saigon), search, source links.
- X task checker: public handle + project + requirement + optional tag,
  generating a tickable checklist with public `x.com/search` verification
  links and progress bar.
- `agent.py` — sample watchlist + brief (`python3 agent.py`, `--json`).
- `server.py` — zero-dependency HTTP dashboard on port 8080
  (`/`, `/api`, `/brief`).

## Run locally
```bash
python3 agent.py        # print brief
python3 server.py       # dashboard on http://localhost:8080
```
