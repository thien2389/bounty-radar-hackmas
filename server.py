#!/usr/bin/env python3
"""Bounty Radar dashboard — Linear/Vercel/Raycast-inspired, bilingual."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from agent import WATCHLIST, brief

PAGE = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bounty Radar — Săn contest miễn phí</title>
<meta name="description" content="Agent theo dõi contest & bounty miễn phí, đếm ngược từng hạn chót. $0 phí vào.">
<style>
:root{--bg:#05070d;--panel:rgba(255,255,255,.045);--line:rgba(255,255,255,.09);--txt:#f4f7ff;--mut:#93a4c3;--acc:#5eead4;--acc2:#818cf8;--warn:#fbbf24}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--txt);-webkit-font-smoothing:antialiased;overflow-x:hidden}
.glow{position:fixed;inset:0;pointer-events:none;background:radial-gradient(720px 420px at 18% -8%,rgba(94,234,212,.20),transparent 60%),radial-gradient(820px 480px at 88% 2%,rgba(129,140,248,.22),transparent 60%),radial-gradient(600px 500px at 50% 115%,rgba(56,189,248,.12),transparent 60%)}
.gridbg{position:fixed;inset:0;pointer-events:none;opacity:.35;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:56px 56px;mask-image:radial-gradient(ellipse 90% 60% at 50% 0%,#000 30%,transparent 75%)}
.wrap{position:relative;max-width:1120px;margin:auto;padding:0 20px 64px}
nav{display:flex;justify-content:space-between;align-items:center;padding:20px 0}
.logo{display:flex;gap:10px;align-items:center;font-weight:800;letter-spacing:-.02em}
.dot{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--acc),var(--acc2));display:grid;place-items:center;font-size:18px;box-shadow:0 8px 28px rgba(94,234,212,.35)}
.pill{border:1px solid var(--line);background:var(--panel);border-radius:999px;padding:7px 13px;font-size:13px;color:var(--mut)}
.pill b{color:var(--acc)}
.hero{text-align:center;padding:44px 0 8px}
.kicker{display:inline-block;border:1px solid rgba(94,234,212,.35);color:var(--acc);background:rgba(94,234,212,.08);padding:6px 14px;border-radius:999px;font-size:13px;font-weight:700}
h1{font-size:clamp(40px,8vw,76px);line-height:1.02;letter-spacing:-.045em;margin:20px 0 14px}
h1 .grad{background:linear-gradient(92deg,var(--acc),#38bdf8,var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--mut);font-size:clamp(15px,2.4vw,19px);line-height:1.6;max-width:680px;margin:0 auto}
.cta{margin-top:26px;display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.btn{border-radius:12px;padding:12px 20px;font-weight:700;font-size:15px;text-decoration:none;border:1px solid var(--line);color:var(--txt);background:var(--panel)}
.btn.main{background:#fff;color:#05070d;border-color:#fff}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:42px 0 8px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:20px;backdrop-filter:blur(8px)}
.stat b{font-size:clamp(26px,4.5vw,40px);letter-spacing:-.03em;display:block}
.stat span{color:var(--mut);font-size:13px}
.toolbar{position:sticky;top:12px;z-index:5;display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:rgba(10,14,24,.78);border:1px solid var(--line);border-radius:16px;padding:10px;margin:26px 0 18px;backdrop-filter:blur(14px)}
button,input{font:inherit}
.chip{background:transparent;color:var(--mut);border:1px solid transparent;border-radius:999px;padding:8px 14px;font-size:14px;font-weight:600;cursor:pointer}
.chip:hover{color:#fff}.chip.on{background:#fff;color:#05070d}
.search{margin-left:auto;background:rgba(255,255,255,.06);border:1px solid var(--line);color:#fff;border-radius:999px;padding:9px 15px;min-width:180px;outline:none}
.search::placeholder{color:#64748f}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}
.card{position:relative;background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.028));border:1px solid var(--line);border-radius:20px;padding:20px;display:flex;flex-direction:column;gap:9px;transition:transform .18s,border-color .18s}
.card:hover{transform:translateY(-3px);border-color:rgba(94,234,212,.45)}
.top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.badge{padding:4px 11px;border-radius:999px;font-size:12px;font-weight:800;letter-spacing:.02em}
.submitted{background:rgba(34,197,94,.16);color:#4ade80}.waiting{background:rgba(251,191,36,.15);color:#fbbf24}
.open{background:rgba(96,165,250,.16);color:#93c5fd}.blocked{background:rgba(248,113,113,.15);color:#fca5a5}
.free{color:var(--acc);font-weight:800;font-size:13px}
.card h2{margin:2px 0 0;font-size:20px;letter-spacing:-.02em}
.prize{font-size:27px;font-weight:850;letter-spacing:-.03em;background:linear-gradient(92deg,#fff,#a5f3fc);-webkit-background-clip:text;background-clip:text;color:transparent}
.count{font-variant-numeric:tabular-nums;font-weight:800;color:var(--warn);font-size:15px}
.meter{height:6px;border-radius:99px;background:rgba(255,255,255,.09);overflow:hidden}
.meter i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--acc),#38bdf8)}
.note{color:#c3d0e8;line-height:1.55;font-size:14px;margin:0;flex:1}
.meta{color:var(--mut);font-size:13px}
.src{align-self:flex-start;color:#7dd3fc;font-weight:700;text-decoration:none;font-size:14px}
.src:hover{text-decoration:underline}
footer{color:#64748f;margin-top:38px;font-size:13px;line-height:1.7;text-align:center}
footer a{color:#93c5fd;text-decoration:none}
@media(max-width:640px){.stats{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}.search{margin-left:0;flex:1}.hero{padding-top:26px}}
</style></head><body><div class="glow"></div><div class="gridbg"></div><div class="wrap">
<nav><div class="logo"><span class="dot">🎯</span>Bounty Radar</div><span class="pill">● <b>Live</b> · Fly.io Sprite</span></nav>
<header class="hero">
<span class="kicker" id="kicker"></span>
<h1 id="h1"></h1><p class="sub" id="sub"></p>
<div class="cta"><a class="btn main" href="#list" id="cta1"></a><a class="btn" href="https://github.com/thien2389/bounty-radar-hackmas" target="_blank" rel="noopener">GitHub ↗</a><button class="btn" id="lang">EN</button></div>
</header>
<section class="stats" id="stats"></section>
<div class="toolbar" id="list"><span id="filters"></span><input class="search" id="q" placeholder="Tìm contest / Search…"></div>
<main class="grid" id="grid"></main>
<footer>Chạy trên Fly.io Sprite + connector Fly.io Machines — khóa nằm ở gateway, không nằm trong Sprite · Giới hạn chi $1, không thẻ<br>
<a href="https://github.com/thien2389/bounty-radar-hackmas">Code GitHub</a> · <a href="/api">API JSON</a> · <a href="/brief">Brief text</a></footer>
</div>
<script>
const DATA=__DATA__;let lang='vi',filter='all';
const T={vi:{k:'✦ Agent săn thưởng · quét mỗi 10 phút',h:'Contest miễn phí.<br><span class="grad">Không sót hạn chót.</span>',sub:'Bounty Radar theo dõi contest & bounty $0 phí vào — không nạp tiền, không gas, không KYC — và đếm ngược từng hạn chót cho anh.',cta:'Xem danh sách ↓',all:'Tất cả',submitted:'✓ Đã nộp',waiting:'◐ Chờ kết quả',open:'● Đang mở',blocked:'✕ Bị chặn',left:'⏳ Còn',closed:'Đã đóng',src:'Link nguồn ↗',total:'contest đang theo dõi',money:'tiền thật nhận / đã chi',fee:'phí vào mỗi contest',scan:'quét lại mỗi',free:'MIỄN PHÍ'},
en:{k:'✦ Bounty agent · scans every 10 minutes',h:'Free contests.<br><span class="grad">Never miss a deadline.</span>',sub:'Bounty Radar tracks $0-entry contests & bounties — no deposits, gas or KYC — with a live countdown to every deadline.',cta:'View the list ↓',all:'All',submitted:'✓ Submitted',waiting:'◐ Waiting',open:'● Open',blocked:'✕ Blocked',left:'⏳',closed:'Closed',src:'Source ↗',total:'contests tracked',money:'real money in / out',fee:'entry fee per contest',scan:'rescans every',free:'FREE'}};
function cd(d){let s=Math.floor((new Date(d)-Date.now())/1000);if(s<0)return T[lang].closed;let dd=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),ss=s%60;return T[lang].left+' '+(dd?dd+'d ':'')+h+'h '+m+'m '+ss+'s'}
function pct(d){let total=30*864e5,left=new Date(d)-Date.now();return Math.max(3,Math.min(100,100-left/total*100))}
function render(){const t=T[lang];document.documentElement.lang=lang;
kicker.textContent=t.k;h1.innerHTML=t.h;sub.textContent=t.sub;cta1.textContent=t.cta;document.getElementById('lang').textContent=lang==='vi'?'EN':'VI';
stats.innerHTML=`<div class="stat"><b>${DATA.length}</b><span>${t.total}</span></div><div class="stat"><b>$0 / $0</b><span>${t.money}</span></div><div class="stat"><b>$0</b><span>${t.fee}</span></div><div class="stat"><b>10′</b><span>${t.scan}</span></div>`;
filters.innerHTML=['all','submitted','waiting','open','blocked'].map(f=>`<button class="chip ${filter===f?'on':''}" data-f="${f}">${t[f]}</button>`).join('');
document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{filter=b.dataset.f;render()});
const q=document.getElementById('q').value.toLowerCase();
grid.innerHTML=DATA.filter(w=>(filter==='all'||w.status===filter)&&w.name.toLowerCase().includes(q))
.sort((a,b)=>a.deadline_utc.localeCompare(b.deadline_utc)).map(w=>`<article class="card">
<div class="top"><span class="badge ${w.status}">${t[w.status]||w.status}</span><span class="free">${t.free}</span></div>
<h2>${w.name}</h2><div class="prize">${w.prize}</div>
<div class="count" data-d="${w.deadline_utc}">${cd(w.deadline_utc)}</div>
<div class="meter"><i style="width:${pct(w.deadline_utc)}%"></i></div>
<p class="note">${lang==='vi'?w.note_vi:w.note_en}</p>
<div class="meta">${w.cost} · ${new Date(w.deadline_utc).toLocaleString(lang==='vi'?'vi-VN':'en-US',{timeZone:'Asia/Saigon',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})} VN</div>
${w.url?`<a class="src" href="${w.url}" target="_blank" rel="noopener">${t.src}</a>`:''}</article>`).join('')||'<p>—</p>'}
document.getElementById('q').oninput=render;
document.getElementById('lang').onclick=()=>{lang=lang==='vi'?'en':'vi';render()};
render();setInterval(()=>document.querySelectorAll('.count').forEach(e=>e.textContent=cd(e.dataset.d)),1000);
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api"):
            body = json.dumps({"watchlist": WATCHLIST, "real_money_received_usd": 0,
                               "real_money_spent_usd": 0}, ensure_ascii=False).encode()
            ctype = "application/json; charset=utf-8"
        elif self.path.startswith("/brief"):
            body, ctype = brief().encode(), "text/plain; charset=utf-8"
        else:
            body = PAGE.replace("__DATA__", json.dumps(WATCHLIST, ensure_ascii=False)).encode()
            ctype = "text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), H).serve_forever()
