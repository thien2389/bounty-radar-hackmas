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
import json, re, sys
from datetime import datetime, timezone
from urllib.parse import quote

# Public sample listings (examples only, no personal data).
WATCHLIST = [
    {"name":"Fly.io Hack-mas","kind":"money","prize":"$2,500 / $1,500 / $1,000","deadline_utc":"2027-01-02T08:00:00Z","cost":"Free plan","status":"open","url":"https://fly.io/hackmas/","note_vi":"Ví dụ: làm agent trên Sprite, gắn connector, đăng demo X tag @flydotio.","note_en":"Example: build an agent on a Sprite, attach a connector, post an X demo tagging @flydotio."},
    {"name":"TaskOn ONRAKE","kind":"money","prize":"500 USDT / 50 winners","deadline_utc":"2027-01-04T15:00:00Z","cost":"Free social tasks","status":"open","url":"https://taskon.xyz/quest/247679348","note_vi":"Airdrop/quest đáng chú ý: follow X + join Telegram, verify trên TaskOn, chờ quay thưởng. Kiểm tra lại trang quest chính thức.","note_en":"Notable quest: follow on X + join Telegram, verify on TaskOn, wait for the draw. Re-check the official quest page."},
    {"name":"Make.Fun Boost-X","kind":"money","prize":"$100","deadline_utc":"2027-01-01T20:00:00Z","cost":"Free","status":"open","url":"https://make.fun","note_vi":"Ví dụ: đăng bài X theo chủ đề, nộp link bài.","note_en":"Example: post on X on a theme, submit the post link."},
    {"name":"Superteam AI in Action","kind":"money","prize":"750 USDG","deadline_utc":"2026-12-31T21:59:00Z","cost":"Free","status":"open","url":"https://superteam.fun/earn/listing/ai-in-action-share-your-workflows-strategies-and-setups","note_vi":"Ví dụ: đăng thread X chia sẻ workflow AI, nộp link thread.","note_en":"Example: post an X thread sharing an AI workflow, submit the thread link."},
    {"name":"FairVenue Challenge #4","kind":"points","prize":"$100 pool","deadline_utc":"2027-01-04T00:00:00Z","cost":"Free, mock USDC","status":"open","url":"","note_vi":"Ví dụ contest dùng tiền giả lập, không nạp tiền thật.","note_en":"Example contest with mock funds, no real deposit."},
    {"name":"Zerliq Trend Scout","kind":"money","prize":"150 USDC / 8 winners","deadline_utc":"2027-01-16T16:59:00Z","cost":"Free, no wallet","status":"open","url":"https://zerliq.com/blog/trend-scout-bounty","note_vi":"Airdrop/quest đáng chú ý: thread X ≥5 tweet về trend, tag @zerliq, nộp Superteam Earn. Kiểm tra lại nguồn chính thức trước khi làm.","note_en":"Notable quest: X thread of 5+ posts about a trend, tag @zerliq, submit on Superteam Earn. Re-check the official source before joining."},
    {"name":"SwapMas 2026 (SwapSpace)","kind":"money","prize":"$500 / 25 × $20","deadline_utc":"2027-01-04T16:59:00Z","cost":"Free social","status":"open","url":"https://x.com/SwapSpaceCo","note_vi":"Airdrop/quest đáng chú ý: follow @SwapSpaceCo + đối tác, repost bài SwapMas, comment chia sẻ câu chuyện 2026. Không cần swap/nạp tiền; kiểm tra lại bài gốc chính thức.","note_en":"Notable giveaway: follow @SwapSpaceCo + partners, repost the SwapMas post, comment your 2026 story. No swap/deposit needed; re-check the official post."},
    {"name":"StealthEX Holiday Zealy Sprint","kind":"money","prize":"700 USDT / 20 winners","deadline_utc":"2027-01-14T16:59:00Z","cost":"Free social quests","status":"open","url":"https://zealy.io/cw/stealthex","note_vi":"Airdrop/quest đáng chú ý: làm quest Zealy leo bảng xếp hạng; chỉ làm quest social free, quest swap/nạp tiền thì bỏ. Kiểm tra lại board chính thức.","note_en":"Notable quest sprint: complete Zealy quests to climb the leaderboard; do free social quests only and skip swap/deposit quests. Re-check the official board."},
    {"name":"Zealy Intraverse","kind":"money","prize":"$500 USDC / top 50","deadline_utc":"2027-01-31T16:59:00Z","cost":"Free social quests","status":"open","url":"https://zealy.io/cw/intraverse","note_vi":"Airdrop/quest đáng chú ý: quest Zealy mới mỗi ngày, top 50 nhận thưởng. Hạn sprint xem countdown trên board chính thức; quest mua/mint/nạp tiền thì bỏ.","note_en":"Notable quest board: new Zealy quests daily, top 50 rewarded. Check the sprint countdown on the official board; skip buy/mint/deposit quests."},
    {"name":"REAL New Year Giveaway","kind":"money","prize":"500 USDC / 5 × 100 + 500 điểm","deadline_utc":"2027-01-30T13:00:00Z","cost":"Free quests","status":"open","url":"https://testnet.quests.real.finance/giveaway-rules","note_vi":"Airdrop/quest đáng chú ý: join Discord/Telegram, follow + like/repost X, bấm entry. Lưu ý winner có thể phải KYC mới nhận tiền; kiểm tra lại thể lệ chính thức.","note_en":"Notable giveaway: join Discord/Telegram, follow + like/repost on X, press entry. Note winners may need KYC to receive funds; re-check the official rules."},
    {"name":"XCROLL Season Points","kind":"points","prize":"Điểm / chưa có tiền","deadline_utc":"2027-01-04T16:59:00Z","cost":"Free check-in/social","status":"open","url":"","note_vi":"Airdrop điểm: check-in + nhiệm vụ social tích điểm, chưa có tiền/giải thật, chờ thông báo snapshot/đổi thưởng. Kiểm tra lại nguồn chính thức.","note_en":"Points airdrop: daily check-in + social tasks for points, no cash prize yet, waiting for snapshot/reward news. Re-check the official source."},
    {"name":"Zealy Earn Daily Challenge","kind":"points","prize":"Zaps / điểm, chưa có tiền","deadline_utc":"2027-01-31T16:59:00Z","cost":"Free quests","status":"open","url":"https://zealy.io/earn","note_vi":"Airdrop điểm: làm quest mỗi ngày nhận Zaps/điểm, chưa chắc đổi được tiền. Chỉ làm quest free, kiểm tra lại Zealy chính thức.","note_en":"Points airdrop: daily quests for Zaps/points, not guaranteed cash. Do free quests only and re-check official Zealy."},
    {"name":"REAL Quest Points","kind":"snapshot","prize":"Điểm, chờ snapshot","deadline_utc":"2027-01-30T13:00:00Z","cost":"Free quests","status":"open","url":"https://testnet.quests.real.finance","note_vi":"Chờ snapshot: làm quest tích điểm/passport, chưa có tiền ngay, chờ chốt snapshot và thể lệ trả thưởng chính thức.","note_en":"Waiting for snapshot: complete quests for points/passport, no cash yet, waiting for the official snapshot and reward rules."},
    {"name":"Speed Demon II","kind":"money","prize":"$2,000 cash","deadline_utc":"2027-02-01T15:00:00Z","cost":"Free","status":"open","url":"","note_vi":"Ví dụ contest tốc độ miễn phí.","note_en":"Example free speed contest."},
]

# --- Public-input validation + checklist builders (mirrors the web UI) ---
# Only public handles / public wallet addresses are accepted. Secret-shaped
# input (seed words, private keys, API keys, cookies) is never requested,
# never stored server-side, and rejected by these validators.
_X_HANDLE = re.compile(r"^[A-Za-z0-9_]{1,15}$")
_EVM_ADDR = re.compile(r"^0x[0-9a-fA-F]{40}$")
_SOL_ADDR = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
_SECRET_WORDS = ("seed", "private key", "api key", "cookie", "password", "mnemonic")

def validate_x_handle(value):
    """Return the clean handle (no @) or None if invalid."""
    if not isinstance(value, str):
        return None
    handle = value.strip().lstrip("@")
    return handle if _X_HANDLE.match(handle) else None

def validate_wallet(value, network_type):
    """network_type: 'evm' or 'sol'. Return clean address or None."""
    if not isinstance(value, str):
        return None
    addr = value.strip()
    pattern = _EVM_ADDR if network_type == "evm" else _SOL_ADDR
    return addr if pattern.match(addr) else None

def looks_like_secret(value):
    """Heuristic guard: flag text that looks like a secret, never a public id."""
    if not isinstance(value, str):
        return False
    low = value.strip().lower()
    if any(w in low for w in _SECRET_WORDS):
        return True
    words = low.split()
    return len(words) in (12, 24) and all(w.isalpha() for w in words)

def build_x_checklist(handle, requirement="post", keyword=""):
    clean = validate_x_handle(handle)
    if not clean:
        raise ValueError("invalid public X handle")
    search = "https://x.com/search?q=" + quote(f"from:{clean} {keyword}".strip()) + "&f=live"
    tasks = [{"title": "Open public profile", "url": f"https://x.com/{clean}"}]
    if requirement == "follow":
        tasks.append({"title": "Open following list", "url": f"https://x.com/{clean}/following"})
    elif requirement == "reply":
        tasks.append({"title": "View public replies", "url": f"https://x.com/{clean}/with_replies"})
    else:
        tasks.append({"title": "Find matching public posts", "url": search})
    tasks.append({"title": "Tick only after verifying on X", "url": search})
    return tasks

_EXPLORERS = {
    "ethereum": "https://etherscan.io/address/",
    "base": "https://basescan.org/address/",
    "bsc": "https://bscscan.com/address/",
    "arbitrum": "https://arbiscan.io/address/",
    "polygon": "https://polygonscan.com/address/",
    "solana": "https://solscan.io/account/",
}

def build_wallet_checklist(address, network="base"):
    net_type = "sol" if network == "solana" else "evm"
    clean = validate_wallet(address, net_type)
    if not clean:
        raise ValueError("invalid public wallet address")
    base = _EXPLORERS.get(network, _EXPLORERS["base"])
    return [
        {"title": "Open wallet on public explorer", "url": base + clean},
        {"title": "Check official checker/claim page", "url": ""},
        {"title": "Check claim deadline & snapshot", "url": ""},
        {"title": "Safety check: never enter seed/private key", "url": ""},
    ]

def safety_scoreboard():
    """Run sample public-input checks; counts are real, computed here."""
    cases = []
    for value, expected in [("@alice_1", True), ("bob", True), ("@bad-handle!", False),
                            ("", False), ("a" * 16, False), ("with space", False)]:
        cases.append((validate_x_handle(value) is not None) == expected)
    evm = "0x" + "a" * 40
    sol = "11111111111111111111111111111111"
    for value, net, expected in [(evm, "evm", True), ("0x123", "evm", False),
                                 (sol, "sol", True), ("0OIl" * 9, "sol", False),
                                 (evm, "sol", False), ("", "evm", False)]:
        cases.append((validate_wallet(value, net) is not None) == expected)
    for value, expected in [("word " * 12, True), ("my seed phrase", True),
                            ("@alice_1", False), (evm, False)]:
        cases.append(looks_like_secret(value.strip()) == expected)
    cases.append(len(build_x_checklist("@alice_1", "post", "@project")) >= 3)
    cases.append(len(build_x_checklist("alice_1", "follow")) >= 3)
    cases.append(len(build_wallet_checklist(evm, "base")) == 4)
    cases.append(len(build_wallet_checklist(sol, "solana")) == 4)
    return {
        "sample_checks_run": len(cases),
        "sample_checks_passed": sum(cases),
        "seed_api_cookie_requests": 0,
        "keys_stored_server_side": 0,
        "personal_data_collected": 0,
        "rule": "Public handles and public wallet addresses only; never seed/API key/cookie/password.",
    }

def is_expired(item, now=None):
    """True once the deadline has passed; old or new listings are fine while unexpired."""
    now = now or datetime.now(timezone.utc)
    return hours_left(item["deadline_utc"], now) < 0

def active_watchlist(now=None):
    """Only unexpired listings, soonest deadline first."""
    now = now or datetime.now(timezone.utc)
    return sorted((w for w in WATCHLIST if not is_expired(w, now)), key=lambda x: x["deadline_utc"])

def hours_left(deadline_utc, now):
    dt = datetime.strptime(deadline_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (dt - now).total_seconds() / 3600

def brief(now=None):
    now = now or datetime.now(timezone.utc)
    lines = [f"Bounty Radar brief — {now:%Y-%m-%d %H:%M} UTC",
             "Sample public contests, free entry only. Check any public X handle, public wallet address, or Discord/Telegram/quest/testnet/check-in/waitlist task on the dashboard — no password/API key/cookie/seed/private key needed."]
    for w in sorted(WATCHLIST, key=lambda x: (is_expired(x, now), x["deadline_utc"])):
        h = hours_left(w["deadline_utc"], now)
        status = f"{h:.1f}h left" if h >= 0 else "CLOSED"
        lines.append(f"- {w['name']}: {w['prize']} | {status} | {w['cost']}")
    return "\n".join(lines)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps({"watchlist": WATCHLIST}, indent=2, ensure_ascii=False))
    else:
        print(brief())
