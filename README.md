# Bounty Radar — Fly.io Hack-mas entry

A public free-contest checker running on a Fly.io Sprite. The **airdrop/public-wallet checker works with no login at all**. For the other checkers, visitors first sign in — **Google / X / Discord / Telegram buttons (demo
OAuth UI, real OAuth not connected yet; clicking creates a demo session
in the browser, no password/API key/cookie taken)** or a **demo account**
(stored only in their own browser, password hashed; never use a real/X
password) — then enter
a **public X handle** and pick a project/requirement (post with tag, follow,
repost, quote, reply) to get a verification checklist built from public
X search links. With or without login they can paste a **public wallet address**
(EVM/Solana), pick a network (Ethereum/Base/BSC/Arbitrum/Polygon/Solana)
and a sample airdrop project to get a reward-check checklist with public
explorer links (Etherscan/BaseScan/BscScan/Arbiscan/Polygonscan/Solscan)
and official checker/claim pages. It also checks other task types after login — **Discord** (join server/role), **Telegram** (join group/channel), **Galxe/Zealy/TaskOn quests**, **testnet/faucet**, **daily check-in** and **email waitlist** — from a public handle/link with tickable checklists and public verification links. A **blog post** introduces Bounty Radar itself — every checker, demo sign-in (Google/X/Discord/Telegram) and the never-ask-for-keys safety rule, with try-it-now calls to action. A **notable blog** section also covers crypto, personal finance and AI: creating a MetaMask wallet safely (public address vs private key/seed, with masked illustrations only), safe airdrop hunting, seed/API-key/cookie scams, quest checking, deadlines/snapshots, emergency funds and verifying AI output — general education only, no investment advice, no promised returns. **Never enter a seed phrase or private
key** — public address only, never sign strange transactions.

**Privacy:** public information only. The app never asks for a password,
API key, cookie or token. The handle is stored only in the visitor's own
browser (localStorage), never sent to a server.

- Demo: https://bounty-radar-cavsr.sprites.app
- Sprite: `bounty-radar` (1 CPU / 1 GB, idle 1m, hard spend limit $1, no card)
- Connector: Fly.io Machines (custom API) — keys stay in the Sprites gateway,
  never inside the Sprite.

## What it does
- Guided presentation layer: compact sticky header with a **☰ hamburger
  menu** — a floating, blurred dropdown in the Linear/Vercel/Raycast
  style (grouped topics, icon tiles, quiet hover, no noisy badges) —
  gathering every topic (unexpired projects, airdrop
  checker, X checker, other tasks, blog, wallet-approval revoke, evidence,
  security game) — tap ☰ to open the topic list, tap a topic to jump
  straight there and the menu closes itself (Esc / tap outside also closes).
  **Sign in / Đăng ký** stay compact in the same header (demo auth opens as
  a modal; logged-in name + logout stay in the header).
  **Single-section views:** the home page shows only **projects + blog**
  (plus the price ticker and footer); picking any item in the ☰ menu —
  projects, blog, airdrop checker, X checker, other tasks, revoke,
  evidence or the security game — shows **only that one section** and
  hides everything else, with a **← Trang chính (Dự án + Blog)** back
  button (the logo and the menu's Trang chính item also return home).
  Views are hash-routed (`#home`, `#airdrop`, `#xchecker`, …) so links
  and the browser back button work; Cmd+K picks switch views the same way. Welcome dialog (optional display
  name stored only in the browser) and live status chips for the Fly.io
  Machines connector, API and public-data-only rule are kept.
- Bilingual VI/EN dashboard: sample public contest/airdrop cards — old or new, featured only while unexpired; expired items are labelled and hidden from the default view (incl.
  REAL New Year, Zealy Intraverse, SwapMas, StealthEX Zealy, ONRAKE,
  Zerliq), live countdowns (Asia/Saigon), search, source links, and clear
  reward labels with filters — 💰 cash/real prize, ⭐ points/no cash yet,
  ⏳ waiting for snapshot. Always re-check the official source.
- Slim glass price ticker (pauses on hover/touch): BTC/ETH/BNB live from
  Binance public API (one grouped request for all 3 symbols, CoinGecko
  fallback throttled to 30s, no key, refreshes every 1s with the update
  time shown to the second);
  SJC/world gold, fuel, WTI/Brent oil and VN-Index shown as clearly
  labelled demo/manual values. Reference only, not investment advice.
- Airdrop/reward wallet checker (**no login required**): public address + network + sample project,
  explorer + official checker links, seed/private-key warning, plus a
  result classification recorded after checking the official page —
  has funds/claimable, no funds yet/waiting snapshot, or not eligible
  (demo classification; the official page is the final source).
- Waitlist result classification: on the waitlist (with queue position),
  not on it, or waiting for confirmation.
- Wallet approval revoke (🛡️): connect a browser wallet (`window.ethereum`
  for EVM, Phantom/Solflare for Solana — never seed/private key), scan open
  ERC-20 approvals via public RPC `Approval` logs + live `allowance()` checks
  (Ethereum, Base, BNB Chain, Arbitrum, Optimism, Polygon, Avalanche, Linea,
  zkSync Era, Scroll, Mantle, Fantom, Celo, Gnosis) or SPL Token/Token-2022
  delegates on Solana, with manual token/spender (or token-account) entry for
  old approvals and explorer approval-checker links. Scan + quote are free:
  estimated revoke gas at the current network gas price plus an **exactly $1
  service fee** shown before signing. Nothing moves until the user ticks the
  quote confirmation and signs in their own wallet; the $1 fee is a separate
  transaction, then each revoke (`approve(spender, 0)` / SPL Revoke) is signed
  individually. Users who do not want the fee can revoke for free via the
  explorer link (network gas only).
- Security game “Never hand over the keys!”: 10 in-page scam scenarios
  (seed-phrase claim pages, fake admins, look-alike domains, cookie/API-key
  requests, unlimited approvals, paid faucets, key-stealing emails, spam
  tokens, login QR codes, safe airdrop checking) with score, streak,
  explanations and a local leaderboard. Fully in-page, no external links,
  no login needed.
- Intro blog post (what Bounty Radar does, safety rules, CTA) + notable blog (crypto / finance / AI): bilingual expandable cards, safety-first, no profit promises.
- Other task checkers: Discord, Telegram, Galxe/Zealy/TaskOn quest, testnet/faucet, daily check-in, email waitlist — public handle/link in, checklist + public links out.
- Pro layer (Linear/Vercel/Raycast style): **Cmd+K / Ctrl+K command
  palette** (also `/` or the ⌕ header button) searching projects, sections
  and quick actions with ↑↓/↵/Esc; **★ favorites** on every project card
  (localStorage, ★ Yêu thích filter); **⤴ share** per project (Web Share
  API or copy a `#p-…` deep link that scrolls to and flashes the card);
  **⏰ deadline alert** banner for projects expiring within 48 hours
  (dismissible per session); **☀️/🌙 light–dark theme** toggle remembered
  in localStorage. All bilingual VI/EN, mobile-friendly.
- X task checker: public handle + project + requirement + optional tag,
  generating a tickable checklist with public `x.com/search` verification
  links and progress bar.
- `agent.py` — sample watchlist + brief (`python3 agent.py`, `--json`),
  public handle/wallet validators, secret-shaped-input guard, X/wallet
  checklist builders and the safety scoreboard computation.
- `server.py` — zero-dependency HTTP dashboard on port 8080
  (`/`, `/api`, `/brief`, `/scoreboard`, `/demo.mp4`, `/demo-poster.jpg`).
- `demo.mp4` — 41-second English demo video (1280×720), plays in-page in
  the Evidence section; ends with the test source pages (this repo,
  `/scoreboard`, `/api`, `/brief`, `test_bounty_radar.py`).
- `test_bounty_radar.py` — automated tests (27 tests): endpoints
  (`/`, `/api`, `/brief`, `/scoreboard`, 404), X-handle and EVM/Solana
  wallet validation, secret guard, and X/wallet checklist generation.

## Evidence & safety scoreboard
The dashboard has an **Evidence & safety scoreboard** section with a short
3-step demo (demo sign-in → enter public info → verify & tick) and real
numbers computed in code by `safety_scoreboard()` in `agent.py`, also served
as JSON at `/scoreboard`: sample checks passed/run (20/20), **0** seed/API
key/cookie requests, **0** keys stored server-side, **0** personal data
collected. Public handles and public wallet addresses only.

## Run locally
```bash
python3 agent.py        # print brief
python3 server.py       # dashboard on http://localhost:8080
```

## Run tests
```bash
python3 -m unittest -v test_bounty_radar.py
# Ran 27 tests ... OK
```

Footer contact chips (compact, no long URLs shown): X [@thiennguyen3312](https://x.com/thiennguyen3312) and Discord `thienbay23` (click to copy), GitHub [thien2389](https://github.com/thien2389).

## Live update - detector-fixed build

> **Ban live da sua giao dien, detector 0 loi.** The deployed Sprite build has the fixed UI and the detector now reports **0 errors**.
>
> **Live demo:** https://bounty-radar-cavsr.sprites.app
>
> The live demo above is the reference build for the detector fix and UI update.





