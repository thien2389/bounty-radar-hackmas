#!/usr/bin/env python3
"""Bounty Radar — public free-contest checker on a Fly.io Sprite.

Anyone can enter a public X handle and a project to get a verification
checklist built from public X search links, or paste a public wallet
address (EVM/Solana) to check airdrop/reward eligibility via public
explorers and official checker pages. Logged-in visitors can also check other task types — Discord (join server/role), Telegram (join group/channel), Galxe/Zealy/TaskOn quests, testnet/faucet, daily check-in and email waitlist — with a public handle/link and public verification links. The app never asks for a password,
API key, cookie, token, seed phrase or private key, and stores nothing
server-side.
Sample contests below are public listings shown as examples.
"""
import json, sys
from datetime import datetime, timezone

# Public sample listings (examples only, no personal data).
WATCHLIST = [
    {"name":"Fly.io Hack-mas","prize":"$2,500 / $1,500 / $1,000","deadline_utc":"2027-01-02T08:00:00Z","cost":"Free plan","status":"open","url":"https://fly.io/hackmas/","note_vi":"Ví dụ: làm agent trên Sprite, gắn connector, đăng demo X tag @flydotio.","note_en":"Example: build an agent on a Sprite, attach a connector, post an X demo tagging @flydotio."},
    {"name":"TaskOn ONRAKE","prize":"500 USDT / 50 winners","deadline_utc":"2027-01-04T15:00:00Z","cost":"Free social tasks","status":"open","url":"https://taskon.xyz/quest/247679348","note_vi":"Ví dụ quest social: follow X + join Telegram, verify trên TaskOn.","note_en":"Example social quest: follow on X + join Telegram, verify on TaskOn."},
    {"name":"Make.Fun Boost-X","prize":"$100","deadline_utc":"2027-01-01T20:00:00Z","cost":"Free","status":"open","url":"https://make.fun","note_vi":"Ví dụ: đăng bài X theo chủ đề, nộp link bài.","note_en":"Example: post on X on a theme, submit the post link."},
    {"name":"Superteam AI in Action","prize":"750 USDG","deadline_utc":"2026-12-31T21:59:00Z","cost":"Free","status":"open","url":"https://superteam.fun/earn/listing/ai-in-action-share-your-workflows-strategies-and-setups","note_vi":"Ví dụ: đăng thread X chia sẻ workflow AI, nộp link thread.","note_en":"Example: post an X thread sharing an AI workflow, submit the thread link."},
    {"name":"FairVenue Challenge #4","prize":"$100 pool","deadline_utc":"2027-01-04T00:00:00Z","cost":"Free, mock USDC","status":"open","url":"","note_vi":"Ví dụ contest dùng tiền giả lập, không nạp tiền thật.","note_en":"Example contest with mock funds, no real deposit."},
    {"name":"Zerliq Trend Scout","prize":"150 USDC / 8 winners","deadline_utc":"2027-01-16T16:59:00Z","cost":"Free, no wallet","status":"open","url":"","note_vi":"Ví dụ: viết bài phân tích xu hướng, nộp link công khai.","note_en":"Example: write a trend analysis, submit a public link."},
    {"name":"Speed Demon II","prize":"$2,000 cash","deadline_utc":"2027-02-01T15:00:00Z","cost":"Free","status":"open","url":"","note_vi":"Ví dụ contest tốc độ miễn phí.","note_en":"Example free speed contest."},
]

def hours_left(deadline_utc, now):
    dt = datetime.strptime(deadline_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (dt - now).total_seconds() / 3600

def brief(now=None):
    now = now or datetime.now(timezone.utc)
    lines = [f"Bounty Radar brief — {now:%Y-%m-%d %H:%M} UTC",
             "Sample public contests, free entry only. Check any public X handle, public wallet address, or Discord/Telegram/quest/testnet/check-in/waitlist task on the dashboard — no password/API key/cookie/seed/private key needed."]
    for w in sorted(WATCHLIST, key=lambda x: x["deadline_utc"]):
        h = hours_left(w["deadline_utc"], now)
        status = f"{h:.1f}h left" if h >= 0 else "CLOSED"
        lines.append(f"- {w['name']}: {w['prize']} | {status} | {w['cost']}")
    return "\n".join(lines)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps({"watchlist": WATCHLIST}, indent=2, ensure_ascii=False))
    else:
        print(brief())
