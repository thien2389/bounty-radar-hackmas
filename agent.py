#!/usr/bin/env python3
"""Bounty Radar — personal free-contest agent on a Fly.io Sprite.

Tracks free-entry contests/bounties only: no entry fees, deposits, gas,
KYC, staking or real-money trading. Serves a bilingual (VI/EN) dashboard
with live countdowns, filters, source links and submission status.
The Sprites connector key stays in the gateway, never in this process.
"""
import json, os, sys
from datetime import datetime, timezone

# status: submitted | waiting | open | blocked | done
WATCHLIST = [
    {"name":"Fly.io Hack-mas","prize":"$2,500 / $1,500 / $1,000","deadline_utc":"2027-01-02T08:00:00Z","cost":"Free plan · $1 credit cap","status":"submitted","url":"https://fly.io/hackmas/","note_vi":"Đã deploy Sprite + connector, đăng X, nộp form (sửa tên Nguyễn Văn Thiện).","note_en":"Sprite + connector deployed, X demo posted, form submitted."},
    {"name":"TaskOn ONRAKE","prize":"500 USDT / 50 winners","deadline_utc":"2027-01-04T15:00:00Z","cost":"Free social tasks","status":"waiting","url":"https://taskon.xyz/quest/247679348","note_vi":"Xong 2/2, chờ quay thưởng. Giữ follow X.","note_en":"2/2 done, waiting for lucky draw. Keep following on X."},
    {"name":"Make.Fun Boost-X (31/12)","prize":"$100","deadline_utc":"2027-01-01T20:00:00Z","cost":"Free","status":"open","url":"https://make.fun","note_vi":"Mở 03:00 VN 01/01, agent tự làm.","note_en":"Opens 03:00 VN Jan 1, agent runs it."},
    {"name":"Make.Fun One Small Skill","prize":"$2","deadline_utc":"2027-01-03T12:05:00Z","cost":"Free","status":"waiting","url":"https://make.fun","note_vi":"Chờ reader mở 07:00 VN 01/01 rồi nộp.","note_en":"Waiting for reader at 07:00 VN Jan 1, then submit."},
    {"name":"Grid904 Finance-2","prize":"12 / 5 / 3 USDC","deadline_utc":"2027-01-01T05:49:00Z","cost":"Free","status":"waiting","url":"https://grid904.com","note_vi":"Đã nộp, chờ chấm.","note_en":"Submitted, awaiting scoring."},
    {"name":"Superteam AI in Action","prize":"750 USDG","deadline_utc":"2026-12-31T21:59:00Z","cost":"Free","status":"blocked","url":"https://superteam.fun/earn/listing/ai-in-action-share-your-workflows-strategies-and-setups","note_vi":"Thread X đã đăng; nộp kẹt xác minh + listing chỉ Ukraine.","note_en":"X thread posted; submission blocked by security check + Ukraine-only listing."},
    {"name":"FairVenue Challenge #4","prize":"$100 pool","deadline_utc":"2027-01-04T00:00:00Z","cost":"Free, mock USDC","status":"open","url":"","note_vi":"Free, tiền giả lập.","note_en":"Free, mock funds."},
    {"name":"Zerliq Trend Scout","prize":"150 USDC / 8 winners","deadline_utc":"2027-01-16T16:59:00Z","cost":"Free, no wallet","status":"open","url":"","note_vi":"Draft sẵn, chờ nộp Superteam.","note_en":"Draft ready, awaiting submission."},
    {"name":"Speed Demon II","prize":"$2,000 cash","deadline_utc":"2027-02-01T15:00:00Z","cost":"Free","status":"open","url":"","note_vi":"Theo dõi, làm khi mở.","note_en":"Watching, act when open."},
]

def hours_left(deadline_utc, now):
    dt = datetime.strptime(deadline_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (dt - now).total_seconds() / 3600

def brief(now=None):
    now = now or datetime.now(timezone.utc)
    lines = [f"Bounty Radar brief — {now:%Y-%m-%d %H:%M} UTC",
             "Rule: free entry only; no deposit/gas/KYC/entry fee. Real money: $0 received / $0 spent."]
    for w in sorted(WATCHLIST, key=lambda x: x["deadline_utc"]):
        h = hours_left(w["deadline_utc"], now)
        status = f"{h:.1f}h left" if h >= 0 else "CLOSED"
        lines.append(f"- [{w['status']}] {w['name']}: {w['prize']} | {status} | {w['cost']}")
    return "\n".join(lines)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps({"watchlist": WATCHLIST, "real_money_received_usd": 0, "real_money_spent_usd": 0}, indent=2, ensure_ascii=False))
    else:
        print(brief())
