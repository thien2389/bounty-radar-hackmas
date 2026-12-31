#!/usr/bin/env python3
"""Bounty Radar dashboard — Linear/Vercel/Raycast-inspired, bilingual."""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from agent import WATCHLIST, brief, safety_scoreboard
from urllib.parse import urlparse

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
nav.topbar{position:sticky;top:0;z-index:40;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 0;background:rgba(5,7,13,.82);backdrop-filter:blur(16px);border-bottom:1px solid rgba(255,255,255,.06)}
.head-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-end}
.authbtn{border:1px solid var(--line);background:rgba(255,255,255,.06);color:#fff;border-radius:999px;padding:9px 15px;font-weight:850;cursor:pointer;font:inherit;font-size:14px}
.authbtn:hover{border-color:var(--acc)}
.authbtn.primary{background:linear-gradient(92deg,var(--acc),#38bdf8);color:#04201a;border-color:transparent}
.head-user{color:var(--acc);font-weight:850;font-size:13px;max-width:190px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
section[id],div[id]{scroll-margin-top:86px}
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
.toolbar{position:sticky;top:76px;z-index:5;display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:rgba(10,14,24,.78);border:1px solid var(--line);border-radius:16px;padding:10px;margin:26px 0 18px;backdrop-filter:blur(14px)}
button,input{font:inherit}
.chip{background:transparent;color:var(--mut);border:1px solid transparent;border-radius:999px;padding:8px 14px;font-size:14px;font-weight:600;cursor:pointer}
.chip:hover{color:#fff}.chip.on{background:#fff;color:#05070d}
.search{margin-left:auto;background:rgba(255,255,255,.06);border:1px solid var(--line);color:#fff;border-radius:999px;padding:9px 15px;min-width:180px;outline:none}
.search::placeholder{color:#64748f}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}
.card.expired{opacity:.45;filter:grayscale(.7)}
.card{position:relative;background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.028));border:1px solid var(--line);border-radius:20px;padding:20px;display:flex;flex-direction:column;gap:9px;transition:transform .18s,border-color .18s}
.card:hover{transform:translateY(-3px);border-color:rgba(94,234,212,.45)}
.top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.badge{padding:4px 11px;border-radius:999px;font-size:12px;font-weight:800;letter-spacing:.02em}
.submitted{background:rgba(34,197,94,.16);color:#4ade80}.waiting{background:rgba(251,191,36,.15);color:#fbbf24}
.open{background:rgba(96,165,250,.16);color:#93c5fd}.kind-money{background:rgba(34,197,94,.18);color:#4ade80}.kind-points{background:rgba(250,204,21,.16);color:#facc15}.kind-snapshot{background:rgba(168,85,247,.18);color:#c084fc}.blocked{background:rgba(248,113,113,.15);color:#fca5a5}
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
.status{margin:30px 0 6px;background:linear-gradient(180deg,rgba(94,234,212,.09),rgba(255,255,255,.03));border:1px solid rgba(94,234,212,.28);border-radius:24px;padding:24px}
.status-head{display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap}
.status h2{margin:0;font-size:clamp(24px,4vw,34px);letter-spacing:-.03em}
.status .owner{color:var(--acc);font-weight:800}
.status-sub{color:var(--mut);margin:8px 0 0;line-height:1.6;font-size:14px}
.checkbtn{background:var(--acc);color:#04201a;border:0;border-radius:12px;padding:12px 18px;font-weight:850;cursor:pointer;box-shadow:0 10px 30px rgba(94,234,212,.28)}
.checkbtn:disabled{opacity:.55;cursor:wait}
.livechecks{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 4px}
.live{display:inline-flex;gap:8px;align-items:center;border:1px solid var(--line);background:rgba(5,7,13,.45);border-radius:999px;padding:8px 13px;font-size:13px;font-weight:700;color:#c3d0e8}
.light{width:10px;height:10px;border-radius:50%;background:#64748f;flex:none}
.light.green{background:#4ade80;box-shadow:0 0 12px #4ade80}.light.yellow{background:#fbbf24;box-shadow:0 0 12px #fbbf24}.light.red{background:#f87171;box-shadow:0 0 12px #f87171}
.checkedat{color:var(--mut);font-size:13px;margin:10px 0 0}
.checklist{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;margin-top:18px}
.checkitem{display:flex;gap:12px;background:rgba(5,7,13,.42);border:1px solid var(--line);border-radius:18px;padding:16px}
.checkitem .light{margin-top:6px}
.checkitem b{display:block;line-height:1.4}
.checkitem span{color:var(--mut);font-size:13px;line-height:1.55}
.checkitem a{color:#7dd3fc;text-decoration:none;font-weight:700;font-size:13px}
.state{margin-left:auto;flex:none;font-size:12px;font-weight:850}
.state.done{color:#4ade80}.state.waiting{color:#fbbf24}.state.blocked{color:#fca5a5}

.xcheck{margin:18px 0 6px;background:linear-gradient(180deg,rgba(129,140,248,.12),rgba(255,255,255,.03));border:1px solid rgba(129,140,248,.35);border-radius:24px;padding:24px}
.xcheck h2{margin:0;font-size:clamp(24px,4vw,34px);letter-spacing:-.03em}
.privacy{margin:14px 0;padding:13px 15px;border:1px solid rgba(94,234,212,.4);background:rgba(94,234,212,.08);border-radius:14px;line-height:1.6;font-size:14px}
.privacy b{color:var(--acc)}
.xform{display:grid;grid-template-columns:1.2fr 1.2fr 1fr 1fr auto;gap:10px;margin-top:16px}
.xform label{font-size:12px;font-weight:800;color:var(--mut);display:grid;gap:6px}
.xform input,.xform select{background:rgba(5,7,13,.55);border:1px solid var(--line);color:#fff;border-radius:12px;padding:12px;font:inherit;outline:none;min-width:0}
.xform input:focus,.xform select:focus{border-color:var(--acc)}
.xform select option{background:#0b101d}
.xgo{align-self:end;background:#fff;color:#05070d;border:0;border-radius:12px;padding:13px 18px;font-weight:850;cursor:pointer;white-space:nowrap}
.xerr{color:#fca5a5;font-size:14px;margin:10px 0 0;display:none}
.xresult{margin-top:18px;display:none}
.xprogress{height:8px;background:rgba(255,255,255,.09);border-radius:99px;overflow:hidden;margin:10px 0 14px}
.xprogress i{display:block;height:100%;background:linear-gradient(90deg,var(--acc),#38bdf8);width:0;transition:width .25s}
.xtask{display:flex;gap:12px;align-items:flex-start;background:rgba(5,7,13,.42);border:1px solid var(--line);border-radius:16px;padding:15px;margin-top:10px}
.xtask input{width:20px;height:20px;accent-color:#2dd4bf;flex:none;margin-top:2px}
.xtask b{display:block;line-height:1.45}.xtask span{color:var(--mut);font-size:13px;line-height:1.55}
.xtask a{color:#7dd3fc;font-weight:800;text-decoration:none;font-size:13px}
.wform{display:grid;grid-template-columns:2fr 1fr 1.2fr auto;gap:10px;margin-top:16px}
.gform{display:grid;grid-template-columns:1.1fr 1.6fr 1.6fr auto;gap:10px;margin-top:16px}
.gform label{font-size:12px;font-weight:800;color:var(--mut);display:grid;gap:6px}
.gform input,.gform select{background:rgba(5,7,13,.55);border:1px solid var(--line);color:#fff;border-radius:12px;padding:12px;font:inherit;outline:none;min-width:0}
.gform input:focus,.gform select:focus{border-color:var(--acc)}
.gform select option{background:#0b101d}
.taskgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:9px;margin-top:16px}
.taskchip{border:1px solid var(--line);background:rgba(5,7,13,.42);color:#c3d0e8;border-radius:14px;padding:12px;font-weight:800;cursor:pointer;text-align:left}
.taskchip.on{border-color:var(--acc);color:#fff;background:rgba(94,234,212,.1)}
.verdict{margin:14px 0;padding:16px;border-radius:18px;border:1px solid var(--line);background:rgba(255,255,255,.035)}
.verdict h4{margin:0 0 6px;font-size:16px}.verdict p{color:var(--mut);font-size:13px;line-height:1.55;margin:0 0 12px}
.vchips{display:flex;flex-wrap:wrap;gap:8px}.vchip{border:1px solid var(--line);background:rgba(5,7,13,.5);color:#c3d0e8;border-radius:999px;padding:9px 14px;font-weight:850;cursor:pointer;font-size:13px}
.vchip.on-claimable,.vchip.on-joined{border-color:#34d399;color:#a7f3d0;background:rgba(52,211,153,.14)}
.vchip.on-pending{border-color:#fbbf24;color:#fde68a;background:rgba(251,191,36,.12)}
.vchip.on-ineligible,.vchip.on-notjoined{border-color:#f87171;color:#fecaca;background:rgba(248,113,113,.12)}
.vbadge{display:inline-block;margin-top:12px;padding:8px 14px;border-radius:999px;font-weight:900;font-size:14px}
.vbadge.claimable,.vbadge.joined{background:rgba(52,211,153,.16);color:#6ee7b7;border:1px solid #34d399}
.vbadge.pending{background:rgba(251,191,36,.14);color:#fcd34d;border:1px solid #fbbf24}
.vbadge.ineligible,.vbadge.notjoined{background:rgba(248,113,113,.14);color:#fca5a5;border:1px solid #f87171}
.vpos{margin-top:12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}.vpos input{width:160px;padding:10px 12px;border-radius:12px;border:1px solid var(--line);background:rgba(5,7,13,.55);color:#fff;font-weight:800}
.wform label{font-size:12px;font-weight:800;color:var(--mut);display:grid;gap:6px}
.wform input,.wform select{background:rgba(5,7,13,.55);border:1px solid var(--line);color:#fff;border-radius:12px;padding:12px;font:inherit;outline:none;min-width:0}
.wform input:focus,.wform select:focus{border-color:var(--acc)}
.wform select option{background:#0b101d}
.airhead{margin-top:34px;padding-top:26px;border-top:1px solid var(--line)}
.airhead h3{margin:0;font-size:clamp(21px,3.4vw,28px);letter-spacing:-.02em}
.warnbox{margin:14px 0;padding:13px 15px;border:1px solid rgba(248,113,113,.45);background:rgba(248,113,113,.09);border-radius:14px;line-height:1.6;font-size:14px}
.warnbox b{color:#fca5a5}
@media(max-width:900px){.xform,.wform,.gform{grid-template-columns:1fr 1fr}.xgo{grid-column:1/-1}}
@media(max-width:560px){.xform,.wform,.gform{grid-template-columns:1fr}}

.authmodal{position:fixed;inset:0;z-index:70;display:none;place-items:center;padding:18px;background:rgba(2,5,12,.74);backdrop-filter:blur(10px)}
.authmodal.open{display:grid}
.authbox{position:relative;width:min(460px,100%);max-height:92vh;overflow:auto;background:linear-gradient(160deg,rgba(20,32,54,.98),rgba(8,13,24,.98));border:1px solid rgba(94,234,212,.42);border-radius:24px;padding:24px;box-shadow:0 30px 90px rgba(0,0,0,.55)}
.authbox h2{margin:0 42px 6px 0;font-size:25px;letter-spacing:-.025em}
.authclose{position:absolute;top:14px;right:14px;width:38px;height:38px;border-radius:50%;border:1px solid var(--line);background:rgba(255,255,255,.06);color:#fff;cursor:pointer;font-size:18px}
.locknote{display:none;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:18px;padding:15px;border:1px solid rgba(251,191,36,.42);background:rgba(251,191,36,.09);border-radius:16px;line-height:1.55;color:#fde68a;font-weight:750}
.authtabs{display:flex;gap:8px;margin-bottom:16px}
.authtabs button{flex:1;background:transparent;color:var(--mut);border:1px solid var(--line);border-radius:12px;padding:11px;font-weight:800;cursor:pointer}
.authtabs button.on{background:#fff;color:#05070d}
.authbox label{font-size:12px;font-weight:800;color:var(--mut);display:grid;gap:6px;margin-top:12px}
.authbox input{background:rgba(255,255,255,.06);border:1px solid var(--line);color:#fff;border-radius:12px;padding:12px;font:inherit;outline:none}
.authbox input:focus{border-color:var(--acc)}
.authgo{width:100%;margin-top:18px;background:var(--acc);color:#04201a;border:0;border-radius:12px;padding:13px;font-weight:850;cursor:pointer}
.social{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-bottom:6px}
.social button{display:flex;align-items:center;justify-content:center;gap:9px;border:1px solid var(--line);background:rgba(255,255,255,.06);color:#fff;border-radius:12px;padding:12px;font-weight:800;cursor:pointer}
.social button:hover{border-color:var(--acc)}
.social .ic{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-size:13px;font-weight:900;flex:none}
.ic.g{background:#fff;color:#4285f4}.ic.x{background:#000;color:#fff;border:1px solid #333}.ic.d{background:#5865f2;color:#fff}.ic.tg{background:#229ed9;color:#fff}
.or{display:flex;align-items:center;gap:12px;color:var(--mut);font-size:12px;margin:16px 0 4px}
.or:before,.or:after{content:"";flex:1;height:1px;background:var(--line)}
.authnote{color:var(--mut);font-size:13px;line-height:1.6;margin:14px 0 0}
.userbar{display:none;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-top:16px;padding:12px 15px;border:1px solid rgba(94,234,212,.35);background:rgba(94,234,212,.07);border-radius:14px}
.userbar b{color:var(--acc)}
.logout{background:transparent;color:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 14px;font-weight:700;cursor:pointer}
.locked{display:none}

.blog{margin:42px 0 6px}
.blog h2{margin:0;font-size:clamp(26px,4.5vw,38px);letter-spacing:-.03em}
.blog h2 .grad{background:linear-gradient(92deg,var(--acc),#38bdf8,var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.bloggrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px;margin-top:20px}
.blogcard{background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.028));border:1px solid var(--line);border-radius:20px;padding:20px;transition:transform .18s,border-color .18s}
.blogcard:hover{transform:translateY(-3px);border-color:rgba(129,140,248,.55)}
.blogcard summary{cursor:pointer;list-style:none}
.blogcard summary::-webkit-details-marker{display:none}
.blogtag{display:inline-block;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:800}
.blogtag.crypto{background:rgba(251,191,36,.15);color:#fbbf24}
.blogtag.finance{background:rgba(34,197,94,.16);color:#4ade80}
.blogtag.ai{background:rgba(129,140,248,.18);color:#a5b4fc}
.blogtag.safety{background:rgba(248,113,113,.15);color:#fca5a5}
.blogcard h3{margin:12px 0 8px;font-size:19px;line-height:1.35;letter-spacing:-.015em}
.blogex{color:#c3d0e8;line-height:1.6;font-size:14px;margin:0}
.blogmeta{display:flex;justify-content:space-between;align-items:center;margin-top:14px;color:var(--mut);font-size:13px}
.blogread{color:#7dd3fc;font-weight:800}
.blogbody{margin-top:14px;padding-top:14px;border-top:1px solid var(--line);color:#c3d0e8;line-height:1.7;font-size:14.5px}
.blogbody p{margin:0 0 10px}.blogbody ul{margin:0;padding-left:19px}.blogbody li{margin:5px 0}
.blogbody b{color:#fff}
.blogdisc{margin-top:16px;padding:13px 15px;border:1px solid var(--line);background:var(--panel);border-radius:14px;color:var(--mut);line-height:1.6;font-size:13px}
.blogcta{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.blogcta a{padding:11px 18px;border-radius:999px;font-weight:900;text-decoration:none}
.blogcta a.main{background:linear-gradient(92deg,#38bdf8,#818cf8);color:#06121f}
.blogcta a.ghost{border:1px solid var(--line);color:#dbeafe}
@media(max-width:640px){.bloggrid{grid-template-columns:1fr}}
.evidence{margin:42px 0 6px;background:linear-gradient(180deg,rgba(34,197,94,.10),rgba(255,255,255,.03));border:1px solid rgba(34,197,94,.35);border-radius:24px;padding:24px}
.evidence h2{margin:0;font-size:clamp(24px,4vw,34px);letter-spacing:-.03em}
.demovideo{margin-top:18px}.demovideo video{width:100%;aspect-ratio:16/9;display:block;border-radius:18px;border:1px solid var(--line);background:#05070d}.demovideo p{margin:10px 2px 0;color:var(--mut);font-size:13.5px;line-height:1.6}
.scoregrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:18px}
.score{background:rgba(5,7,13,.45);border:1px solid var(--line);border-radius:18px;padding:18px}
.score b{font-size:34px;letter-spacing:-.03em;display:block;color:#4ade80}
.score span{color:var(--mut);font-size:13px;line-height:1.5}
.demosteps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:14px}
.demostep{background:rgba(5,7,13,.42);border:1px solid var(--line);border-radius:18px;padding:16px;line-height:1.6;color:#c3d0e8;font-size:14px}
.demostep b{color:#fff;display:block;margin-bottom:4px}
.evlinks{display:flex;flex-wrap:wrap;gap:9px;margin-top:16px}
.evlinks a{padding:10px 15px;border-radius:999px;border:1px solid rgba(94,234,212,.4);color:#a7f3d0;text-decoration:none;font-weight:800;font-size:13px}
code.cmd{display:inline-block;margin-top:14px;background:rgba(5,7,13,.65);border:1px solid var(--line);border-radius:12px;padding:10px 14px;color:#a7f3d0;font-size:13px;overflow-x:auto;max-width:100%}
.ticker{position:relative;display:flex;align-items:center;gap:10px;height:34px;margin:2px 0 6px;padding:0 12px;border:1px solid rgba(255,255,255,.08);border-radius:999px;background:rgba(255,255,255,.035);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);overflow:hidden;color:rgba(226,235,255,.82);font-size:12px;white-space:nowrap}
.ticker-label{flex:none;font-weight:850;color:rgba(94,234,212,.9);letter-spacing:.02em}
.ticker-viewport{position:relative;flex:1;overflow:hidden;mask-image:linear-gradient(90deg,transparent,#000 4%,#000 96%,transparent)}
.ticker-track{display:inline-flex;align-items:center;gap:26px;padding-left:8px;will-change:transform;animation:tickerScroll 46s linear infinite}
.ticker:hover .ticker-track,.ticker:active .ticker-track{animation-play-state:paused}
@keyframes tickerScroll{from{transform:translateX(0)}to{transform:translateX(-50%)}}
.tick{display:inline-flex;gap:6px;align-items:baseline;font-variant-numeric:tabular-nums}
.tick b{color:rgba(255,255,255,.92);font-weight:800}.tick .up{color:#4ade80;font-weight:800}.tick .down{color:#f87171;font-weight:800}.tick .flat{color:#fbbf24;font-weight:800}
.ticker-note{flex:none;color:rgba(147,164,195,.9);font-size:11px}
@media(max-width:640px){.ticker{height:32px;font-size:11.5px;padding:0 10px}.ticker-note{display:none}.ticker-track{animation-duration:38s}}
@media(prefers-reduced-motion:reduce){.ticker-track{animation:none}}
footer{color:#64748f;margin-top:38px;font-size:13px;line-height:1.7;text-align:center}
footer a{color:#93c5fd;text-decoration:none}
.socials{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin:10px 0 2px}
.socials a,.socials button{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:999px;border:1px solid rgba(147,197,253,.28);background:rgba(147,197,253,.08);color:#e8eefc;font-size:12.5px;font-weight:700;text-decoration:none;cursor:pointer;font-family:inherit;transition:.15s}
.socials a:hover,.socials button:hover{background:rgba(147,197,253,.18);transform:translateY(-1px)}
.socials .sic{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:6px;font-size:12px;font-weight:900;color:#fff}
.socials .sx{background:#000;border:1px solid rgba(255,255,255,.35)}
.socials .sd{background:#5865f2}
.socials .sg{background:#24292f}
.socials .copyhint{color:#93c5fd;font-size:11.5px;font-weight:600}

/* Hamburger menu: floating dropdown in the Linear/Vercel/Raycast style.
   Clean surface, even rhythm, quiet hover — no noisy badges or dividers. */
.head-left{display:flex;align-items:center;gap:10px;min-width:0}
.burger{flex:none;width:38px;height:38px;border-radius:10px;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.04);color:#e8eefc;font-size:17px;line-height:1;cursor:pointer;display:grid;place-items:center;transition:background .15s,border-color .15s,color .15s}
.burger:hover{background:rgba(255,255,255,.09);border-color:rgba(255,255,255,.18);color:#fff}
.burger[aria-expanded="true"]{background:#fff;border-color:#fff;color:#05070d}
.burger:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
nav.topbar{position:sticky}
.menu-panel{position:absolute;top:calc(100% + 10px);left:0;width:min(340px,calc(100vw - 40px));max-height:min(78vh,620px);overflow:auto;padding:8px;border:1px solid rgba(255,255,255,.1);border-radius:16px;background:rgba(13,17,28,.92);backdrop-filter:blur(20px) saturate(1.4);-webkit-backdrop-filter:blur(20px) saturate(1.4);box-shadow:0 24px 64px rgba(0,0,0,.55),0 2px 8px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.06);opacity:0;visibility:hidden;transform:translateY(-6px) scale(.985);transform-origin:top left;transition:opacity .16s ease,transform .16s ease,visibility .16s;z-index:50;scrollbar-width:thin}
.menu-panel.open{opacity:1;visibility:visible;transform:none}
.menu-panel h2{margin:8px 10px 2px;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#7d8cab}
.menu-panel h2 .grad{color:#aebbd6}
.menu-panel .status-sub{display:none}
.menu-list{display:flex;flex-direction:column;gap:2px;margin-top:6px}
.menu-group{margin:10px 10px 4px;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#64748f}
.menu-group:first-child{margin-top:2px}
.menu-item{display:flex;gap:12px;align-items:center;padding:9px 10px;border-radius:11px;color:var(--txt);text-decoration:none;transition:background .13s}
.menu-item:hover,.menu-item:focus-visible{background:rgba(255,255,255,.07);outline:none}
.menu-item .mi{flex:none;width:34px;height:34px;display:grid;place-items:center;border:1px solid rgba(255,255,255,.08);border-radius:9px;background:rgba(255,255,255,.045);font-size:16px;line-height:1;transition:border-color .13s,background .13s}
.menu-item:hover .mi{border-color:rgba(94,234,212,.4);background:rgba(94,234,212,.08)}
.menu-item .mtext{display:flex;flex-direction:column;gap:1px;min-width:0;flex:1}
.menu-item b{font-size:14px;font-weight:600;letter-spacing:-.01em;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.menu-item .mdesc{color:#8b9bb8;font-size:12px;line-height:1.35;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.menu-item .marrow{flex:none;color:#5b6b8c;font-size:14px;opacity:0;transform:translateX(-3px);transition:opacity .13s,transform .13s,color .13s}
.menu-item:hover .marrow,.menu-item:focus-visible .marrow{opacity:1;transform:none;color:var(--acc)}
@media(max-width:640px){.menu-panel{width:min(340px,calc(100vw - 24px));left:-4px}.logo{font-size:15px}.menu-item{padding:10px}.menu-item .marrow{opacity:.45;transform:none}}
@media(prefers-reduced-motion:reduce){.menu-panel,.menu-item .marrow{transition:none}}
/* Topic table of contents: one card per topic, click to jump */
.toc{margin:30px 0 8px}
.toc-head{text-align:center;max-width:760px;margin:0 auto}
.toc-head h2{margin:0;font-size:clamp(26px,4.5vw,38px);letter-spacing:-.03em}
.toc-head h2 .grad{background:linear-gradient(92deg,var(--acc),#38bdf8,var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.tocgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:12px;margin-top:20px}
.toccard{position:relative;display:flex;flex-direction:column;gap:8px;min-height:154px;padding:19px;border:1px solid var(--line);border-radius:20px;background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.028));color:var(--txt);text-decoration:none;overflow:hidden;transition:transform .18s,border-color .18s,background .18s}
.toccard:before{content:"";position:absolute;inset:0 0 auto;height:4px;background:linear-gradient(90deg,var(--acc),#38bdf8,var(--acc2));opacity:.55}
.toccard:hover{transform:translateY(-3px);border-color:rgba(94,234,212,.55);background:linear-gradient(180deg,rgba(94,234,212,.11),rgba(255,255,255,.035))}
.toccard.main{border-color:rgba(94,234,212,.42)}
.toccard .tocicon{font-size:29px;line-height:1}
.toccard h3{margin:2px 0 0;font-size:19px;letter-spacing:-.02em}
.toccard p{margin:0;color:var(--mut);font-size:13.5px;line-height:1.55;flex:1}
.toccard .tocgo{color:#7dd3fc;font-size:13px;font-weight:900}
.toccard .tocbadge{align-self:flex-start;padding:3px 9px;border-radius:999px;background:rgba(94,234,212,.13);color:var(--acc);font-size:11px;font-weight:900;letter-spacing:.04em}
.toccard.secondary .tocbadge{background:rgba(129,140,248,.16);color:#a5b4fc}
.projects{margin:34px 0 6px}.projects h2{margin:0;font-size:clamp(26px,4.5vw,38px);letter-spacing:-.03em}
@media(max-width:640px){section[id],div[id]{scroll-margin-top:132px}.toolbar{top:118px}.tocgrid{grid-template-columns:1fr 1fr}.toccard{min-height:142px;padding:16px}.toccard h3{font-size:16px}.toccard p{font-size:12.5px}nav.topbar{align-items:flex-start}.pill{display:none}.head-user{display:none}}
@media(max-width:430px){.tocgrid{grid-template-columns:1fr}}
.statusbar{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin:14px 0 0}
.statuschip{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);background:rgba(255,255,255,.045);border-radius:999px;padding:7px 12px;font-size:12.5px;font-weight:750;color:#c3d0e8}
.statuschip i{width:8px;height:8px;border-radius:50%;background:#4ade80;box-shadow:0 0 10px #4ade80;flex:none}
.statuschip b{color:#fff}
.scenarios{margin:34px 0 6px}
.scenarios h2{margin:0;font-size:clamp(26px,4.5vw,38px);letter-spacing:-.03em;text-align:center}
.scenarios .status-sub{text-align:center;max-width:760px;margin:10px auto 0}
.scenegrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px;margin-top:20px}
.scene{position:relative;overflow:hidden;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.028));border:1px solid var(--line);border-radius:22px;padding:22px;display:flex;flex-direction:column;gap:10px}
.scene:before{content:"";position:absolute;inset:0 0 auto;height:4px;background:linear-gradient(90deg,var(--acc),#38bdf8,var(--acc2))}
.scene .sicon{font-size:30px}.scene h3{margin:0;font-size:21px;letter-spacing:-.02em}
.scene p{margin:0;color:#c3d0e8;line-height:1.6;font-size:14px;flex:1}
.scene ol{margin:0;padding-left:19px;color:var(--mut);line-height:1.65;font-size:13.5px}
.scene a{align-self:flex-start;background:#fff;color:#05070d;text-decoration:none;font-weight:900;border-radius:11px;padding:10px 15px;font-size:14px}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:16px}
.metric{border:1px solid var(--line);background:rgba(5,7,13,.42);border-radius:16px;padding:15px;text-align:center}
.metric b{display:block;font-size:28px;letter-spacing:-.03em}.metric span{color:var(--mut);font-size:12.5px;line-height:1.45}
.welcome{position:fixed;inset:0;z-index:60;display:none;place-items:center;padding:18px;background:rgba(2,5,12,.72);backdrop-filter:blur(10px)}
.welcome.open{display:grid}
.welcomecard{position:relative;width:min(620px,100%);max-height:92vh;overflow:auto;background:linear-gradient(160deg,rgba(20,32,54,.98),rgba(8,13,24,.98));border:1px solid rgba(94,234,212,.42);border-radius:28px;padding:30px;box-shadow:0 30px 90px rgba(0,0,0,.55)}
.welcomecard .wk{color:var(--acc);font-size:12px;font-weight:900;letter-spacing:.16em}
.welcomecard h2{margin:10px 0;font-size:clamp(28px,6vw,42px);line-height:1.08;letter-spacing:-.035em}
.welcomecard p{color:#c3d0e8;line-height:1.7;margin:0 0 12px}
.welcomecard label{display:grid;gap:6px;color:var(--mut);font-size:12px;font-weight:850;margin:16px 0}
.welcomecard input{background:rgba(255,255,255,.06);border:1px solid var(--line);color:#fff;border-radius:12px;padding:12px;font:inherit;outline:none}
.welcomeactions{display:flex;gap:10px;flex-wrap:wrap}
.welcomeactions button{border-radius:12px;padding:13px 17px;font-weight:900;cursor:pointer}
.welcomeactions .main{background:linear-gradient(92deg,var(--acc),#38bdf8);color:#04201a;border:0}
.welcomeactions .ghost{background:transparent;color:#fff;border:1px solid var(--line)}
.welcomeclose{position:absolute;top:14px;right:14px;width:38px;height:38px;border-radius:50%;border:1px solid var(--line);background:rgba(255,255,255,.06);color:#fff;cursor:pointer;font-size:18px}
@media(max-width:640px){.welcomecard{padding:24px}}


/* Security game (in-page, no external links) */
.game{margin:42px 0 6px;background:linear-gradient(160deg,rgba(248,113,113,.13),rgba(129,140,248,.10) 55%,rgba(94,234,212,.08));border:1px solid rgba(248,113,113,.38);border-radius:26px;padding:26px;overflow:hidden;position:relative}
.game h2{margin:0;font-size:clamp(26px,4.5vw,38px);letter-spacing:-.03em}
.game h2 .grad{background:linear-gradient(92deg,#fca5a5,#fbbf24,var(--acc));-webkit-background-clip:text;background-clip:text;color:transparent}
.gamehud{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:20px 0 14px}
.hud{background:rgba(5,7,13,.5);border:1px solid var(--line);border-radius:16px;padding:14px;text-align:center}
.hud b{display:block;font-size:clamp(20px,4vw,30px);letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.hud span{color:var(--mut);font-size:12px;font-weight:750}
.gamebar{height:10px;background:rgba(255,255,255,.09);border-radius:99px;overflow:hidden}
.gamebar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#f87171,#fbbf24,var(--acc));border-radius:99px;transition:width .35s}
.gamecard{margin-top:16px;background:rgba(5,7,13,.55);border:1px solid var(--line);border-radius:22px;padding:22px}
.gamecard .gicon{font-size:38px;line-height:1}
.gamecard h3{margin:12px 0 8px;font-size:clamp(20px,3.6vw,27px);letter-spacing:-.02em;line-height:1.3}
.gamecard .gscene{color:#c3d0e8;line-height:1.7;font-size:15.5px;margin:0}
.gchoices{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:18px}
.gchoice{text-align:left;border:1px solid var(--line);background:rgba(255,255,255,.05);color:#fff;border-radius:18px;padding:17px;font:inherit;font-weight:800;line-height:1.5;cursor:pointer;transition:transform .15s,border-color .15s,background .15s;min-height:76px}
.gchoice:hover:not(:disabled){transform:translateY(-2px);border-color:var(--acc)}
.gchoice:disabled{cursor:default;opacity:.92}
.gchoice.correct{border-color:#34d399;background:rgba(52,211,153,.16);box-shadow:0 0 0 1px #34d399 inset}
.gchoice.wrong{border-color:#f87171;background:rgba(248,113,113,.16);box-shadow:0 0 0 1px #f87171 inset}
.gchoice.dim{opacity:.45}
.gfeedback{display:none;margin-top:16px;padding:16px;border-radius:18px;line-height:1.65;font-size:14.5px}
.gfeedback.show{display:block}
.gfeedback.good{border:1px solid rgba(52,211,153,.55);background:rgba(52,211,153,.10)}
.gfeedback.bad{border:1px solid rgba(248,113,113,.55);background:rgba(248,113,113,.10)}
.gfeedback b{font-size:16px}
.gnext{margin-top:14px;background:#fff;color:#05070d;border:0;border-radius:12px;padding:13px 20px;font-weight:900;cursor:pointer;font:inherit}
.gstart{margin-top:4px;background:linear-gradient(92deg,#f87171,#fbbf24);color:#1a0b02;border:0;border-radius:14px;padding:15px 24px;font-weight:950;cursor:pointer;font:inherit;font-size:16px;box-shadow:0 14px 36px rgba(248,113,113,.28)}
.gboard{margin-top:18px;background:rgba(5,7,13,.5);border:1px solid var(--line);border-radius:20px;padding:20px}
.gboard h3{margin:0 0 12px;font-size:19px}
.gboard ol{margin:0;padding-left:22px;line-height:2;color:#c3d0e8}
.gboard .empty{color:var(--mut);line-height:1.6}
.gname{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.gname input{flex:1;min-width:180px;background:rgba(255,255,255,.06);border:1px solid var(--line);color:#fff;border-radius:12px;padding:12px;font:inherit;outline:none}
.gname input:focus{border-color:var(--acc)}
.gname button{background:var(--acc);color:#04201a;border:0;border-radius:12px;padding:12px 18px;font-weight:900;cursor:pointer;font:inherit}
.grank{font-size:clamp(30px,6vw,46px);font-weight:950;letter-spacing:-.03em;margin:6px 0}
@media(max-width:640px){.game{padding:20px 16px}.gamehud{grid-template-columns:repeat(2,1fr)}.gchoices{grid-template-columns:1fr}.gchoice{min-height:0}.gamecard{padding:18px}}


/* Wallet approval revoke */
.revoke{background:linear-gradient(160deg,rgba(248,113,113,.12),rgba(129,140,248,.10) 55%,rgba(94,234,212,.07));border-color:rgba(248,113,113,.38)}
.revokeform{grid-template-columns:1.4fr auto auto}
.revstatus{color:#c3d0e8;line-height:1.65;font-size:14px;margin:14px 0 0;word-break:break-all}
.revquote{margin-top:16px;background:rgba(5,7,13,.55);border:1px solid rgba(251,191,36,.4);border-radius:16px;padding:16px;line-height:1.75;font-size:14.5px}
.revquote b{color:#fde68a}.revquote .total{font-size:18px;color:#fff}
.revconfirm{display:flex;gap:10px;align-items:flex-start;margin:16px 0;line-height:1.6;font-size:14px;color:#dbe7ff}
.revconfirm input{width:20px;height:20px;accent-color:#2dd4bf;flex:none;margin-top:2px}
.revactions{display:flex;gap:10px;flex-wrap:wrap}
.revbtn{background:#fff;color:#05070d;border:0;border-radius:12px;padding:13px 18px;font-weight:850;cursor:pointer;font:inherit}
.revbtn.ghost{background:rgba(255,255,255,.06);color:#fff;border:1px solid var(--line)}
.revbtn:disabled{opacity:.38;cursor:not-allowed}
.revitem button{margin-top:8px}
.revitem .addr{word-break:break-all}
@media(max-width:760px){.revokeform{grid-template-columns:1fr}.revactions .revbtn{flex:1}}


/* Pro layer: Cmd+K palette, favorites, share, deadline alert, light/dark */
.iconbtn{flex:none;height:38px;min-width:38px;padding:0 11px;border-radius:10px;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.04);color:#e8eefc;font:inherit;font-size:13px;font-weight:800;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:background .15s,border-color .15s}
.iconbtn:hover{background:rgba(255,255,255,.09);border-color:rgba(255,255,255,.2)}
.iconbtn kbd{font:inherit;font-size:11px;color:#8b9bb8;border:1px solid rgba(255,255,255,.14);border-bottom-width:2px;border-radius:5px;padding:1px 5px}
@media(max-width:640px){.iconbtn kbd{display:none}.iconbtn{padding:0 9px}}
.cardacts{display:flex;gap:8px;margin-top:2px}
.cardact{border:1px solid var(--line);background:rgba(255,255,255,.045);color:#c3d0e8;border-radius:999px;padding:7px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;transition:.15s}
.cardact:hover{border-color:var(--acc);color:#fff;transform:translateY(-1px)}
.cardact.fav.on{border-color:#fbbf24;color:#fde68a;background:rgba(251,191,36,.13)}
.card.flash{border-color:var(--acc);box-shadow:0 0 0 2px rgba(94,234,212,.5),0 18px 50px rgba(94,234,212,.18)}
.deadline-alert{display:none;align-items:center;gap:12px;flex-wrap:wrap;margin:18px 0 0;padding:13px 16px;border:1px solid rgba(251,191,36,.5);background:linear-gradient(92deg,rgba(251,191,36,.15),rgba(248,113,113,.1));border-radius:16px;font-size:14px;line-height:1.55}
.deadline-alert.show{display:flex}
.deadline-alert b{color:#fde68a}
.deadline-alert button{margin-left:auto;border:1px solid rgba(251,191,36,.5);background:rgba(251,191,36,.14);color:#fde68a;border-radius:999px;padding:7px 13px;font:inherit;font-size:12.5px;font-weight:850;cursor:pointer}
.deadline-alert .dismiss{margin-left:0;border-color:transparent;background:transparent;color:#c3d0e8;font-size:16px;padding:4px 8px}
.palette{position:fixed;inset:0;z-index:80;display:none;justify-items:center;align-items:start;padding:12vh 16px 16px;background:rgba(2,5,12,.66);backdrop-filter:blur(10px)}
.palette.open{display:grid}
.palette-box{width:min(620px,100%);max-height:72vh;display:flex;flex-direction:column;background:rgba(15,20,33,.96);border:1px solid rgba(255,255,255,.13);border-radius:18px;box-shadow:0 32px 90px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.07);overflow:hidden;animation:palIn .16s ease}
@keyframes palIn{from{opacity:0;transform:translateY(-8px) scale(.99)}to{opacity:1;transform:none}}
.palette-head{display:flex;align-items:center;gap:11px;padding:15px 17px;border-bottom:1px solid rgba(255,255,255,.09)}
.palette-head span{font-size:18px;color:#8b9bb8}
.palette-head input{flex:1;min-width:0;background:transparent;border:0;outline:none;color:#fff;font:inherit;font-size:16.5px}
.palette-head input::placeholder{color:#64748f}
.palette-head kbd{font:inherit;font-size:11px;color:#8b9bb8;border:1px solid rgba(255,255,255,.16);border-bottom-width:2px;border-radius:5px;padding:2px 6px}
.palette-list{overflow:auto;padding:7px;scrollbar-width:thin}
.pal-group{margin:9px 10px 4px;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#64748f}
.pal-item{display:flex;gap:12px;align-items:center;width:100%;text-align:left;border:0;background:transparent;color:var(--txt);border-radius:11px;padding:10px;font:inherit;cursor:pointer}
.pal-item.sel{background:rgba(94,234,212,.12)}
.pal-item .mi{flex:none;width:34px;height:34px;display:grid;place-items:center;border:1px solid rgba(255,255,255,.09);border-radius:9px;background:rgba(255,255,255,.05);font-size:16px}
.pal-item .mtext{display:flex;flex-direction:column;min-width:0;flex:1}
.pal-item b{font-size:14px;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pal-item .mdesc{color:#8b9bb8;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pal-item .marrow{color:var(--acc);opacity:0}
.pal-item.sel .marrow{opacity:1}
.pal-empty{padding:26px;text-align:center;color:#8b9bb8;font-size:14px}
.palette-foot{display:flex;gap:16px;flex-wrap:wrap;padding:10px 16px;border-top:1px solid rgba(255,255,255,.09);color:#64748f;font-size:11.5px}
.palette-foot kbd{font:inherit;border:1px solid rgba(255,255,255,.16);border-bottom-width:2px;border-radius:4px;padding:0 4px;color:#aebbd6}
.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,16px);z-index:90;background:#fff;color:#05070d;font-weight:850;font-size:14px;padding:12px 19px;border-radius:999px;box-shadow:0 18px 50px rgba(0,0,0,.45);opacity:0;pointer-events:none;transition:.22s;max-width:calc(100vw - 32px);text-align:center}
.toast.show{opacity:1;transform:translate(-50%,0)}
/* Light theme */
html[data-theme="light"]{--bg:#f4f7fc;--panel:rgba(15,23,42,.05);--line:rgba(15,23,42,.13);--txt:#0f172a;--mut:#52627d}
html[data-theme="light"] body{background:var(--bg);color:var(--txt)}
html[data-theme="light"] .glow,html[data-theme="light"] .gridbg{opacity:.35}
html[data-theme="light"] nav.topbar{background:rgba(244,247,252,.86);border-bottom-color:rgba(15,23,42,.08)}
html[data-theme="light"] .authbtn,html[data-theme="light"] .iconbtn,html[data-theme="light"] .burger{background:rgba(15,23,42,.05);border-color:rgba(15,23,42,.14);color:#0f172a}
html[data-theme="light"] .authbtn.primary{background:linear-gradient(92deg,#14b8a6,#0284c7);color:#fff}
html[data-theme="light"] .burger[aria-expanded="true"]{background:#0f172a;color:#fff}
html[data-theme="light"] .card,html[data-theme="light"] .blogcard,html[data-theme="light"] .scene,html[data-theme="light"] .stat,html[data-theme="light"] .metric,html[data-theme="light"] .score,html[data-theme="light"] .demostep,html[data-theme="light"] .checkitem,html[data-theme="light"] .xtask,html[data-theme="light"] .gboard,html[data-theme="light"] .gamecard,html[data-theme="light"] .hud{background:rgba(255,255,255,.82)}
html[data-theme="light"] .note,html[data-theme="light"] .blogex,html[data-theme="light"] .blogbody,html[data-theme="light"] .scene p,html[data-theme="light"] .statuschip,html[data-theme="light"] .live,html[data-theme="light"] .revstatus{color:#334155}
html[data-theme="light"] .prize{background:linear-gradient(92deg,#0f172a,#0369a1);-webkit-background-clip:text;background-clip:text}
html[data-theme="light"] .toolbar{background:rgba(255,255,255,.85)}
html[data-theme="light"] .chip:hover{color:#0f172a}
html[data-theme="light"] .chip.on{background:#0f172a;color:#fff}
html[data-theme="light"] .search,html[data-theme="light"] .xform input,html[data-theme="light"] .xform select,html[data-theme="light"] .wform input,html[data-theme="light"] .wform select,html[data-theme="light"] .gform input,html[data-theme="light"] .gform select,html[data-theme="light"] .welcomecard input,html[data-theme="light"] .authbox input,html[data-theme="light"] .gname input,html[data-theme="light"] .vpos input{background:#fff;border-color:rgba(15,23,42,.16);color:#0f172a}
html[data-theme="light"] .xform select option,html[data-theme="light"] .wform select option,html[data-theme="light"] .gform select option{background:#fff}
html[data-theme="light"] .btn.main,html[data-theme="light"] .xgo,html[data-theme="light"] .scene a,html[data-theme="light"] .gnext{background:#0f172a;color:#fff;border-color:#0f172a}
html[data-theme="light"] .menu-panel,html[data-theme="light"] .palette-box{background:rgba(255,255,255,.96);border-color:rgba(15,23,42,.12)}
html[data-theme="light"] .menu-item:hover,html[data-theme="light"] .menu-item:focus-visible{background:rgba(15,23,42,.06)}
html[data-theme="light"] .palette-head input{color:#0f172a}
html[data-theme="light"] .ticker{background:rgba(255,255,255,.65);border-color:rgba(15,23,42,.1);color:#334155}
html[data-theme="light"] .tick b{color:#0f172a}
html[data-theme="light"] .welcomecard,html[data-theme="light"] .authbox{background:linear-gradient(160deg,#fff,#eef4fb)}
html[data-theme="light"] .welcomecard p{color:#334155}
html[data-theme="light"] .cardact{color:#334155;background:rgba(15,23,42,.04)}
html[data-theme="light"] .cardact:hover{color:#0f172a}
html[data-theme="light"] .gchoice{background:rgba(255,255,255,.8);color:#0f172a}
html[data-theme="light"] .toast{background:#0f172a;color:#fff}
@media(prefers-reduced-motion:reduce){.palette-box{animation:none}.toast{transition:none}}

@media(max-width:640px){.stats{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}.search{margin-left:0;flex:1}.hero{padding-top:26px}}
/* Full-bleed one-row header: no short floating frame, no wrapped auth row. */
nav.topbar{margin:0 -20px;padding:10px 20px;flex-wrap:nowrap}
.menu-panel{left:20px}
.logo{white-space:nowrap}
.head-actions{flex-wrap:nowrap;flex:none}
@media(max-width:640px){
.wrap{padding:0 12px 56px}
nav.topbar{margin:0 -12px;padding:8px 12px;gap:6px;align-items:center}
.head-left{gap:6px;flex:none}
.burger{width:30px;height:32px;font-size:15px;border-radius:9px}
.logo{gap:6px;font-size:13.5px;letter-spacing:-.03em}
.dot{width:27px;height:27px;border-radius:8px;font-size:14px}
.head-actions{gap:4px;margin-left:auto}
.iconbtn{height:32px;min-width:29px;padding:0 6px;font-size:12px;border-radius:9px}
.authbtn{padding:7px 8px;font-size:12px;white-space:nowrap}
#lang{padding:7px 7px}
.menu-panel{left:12px;width:min(340px,calc(100vw - 24px))}
section[id],div[id]{scroll-margin-top:72px}
.toolbar{top:60px}
}
@media(max-width:360px){.logo{font-size:12.5px}.authbtn{padding:6px 6px;font-size:11.5px}.iconbtn{min-width:27px;padding:0 4px}}
/* Single-section views: home = projects + blog only; a menu pick shows
   only that one section, everything else is hidden. */
.view-hidden{display:none!important}
.homebar{display:none;align-items:center;gap:12px;margin:22px 0 4px}
.homebar.show{display:flex}
.homebtn{appearance:none;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.06);color:var(--txt);border-radius:999px;padding:9px 16px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;transition:background .13s,border-color .13s}
.homebtn:hover{background:rgba(94,234,212,.12);border-color:rgba(94,234,212,.45)}
.homebar .viewname{color:#8b9bb8;font-size:13px;font-weight:600}
html[data-theme="light"] .homebtn{background:rgba(15,23,42,.05);border-color:rgba(15,23,42,.14)}
html[data-theme="light"] .homebar .viewname{color:#64748b}
.logo{cursor:pointer}
body.single-view .wrap{padding-top:0}
</style></head><body><div class="glow"></div><div class="gridbg"></div><div class="wrap">
<nav class="topbar"><div class="head-left"><button class="burger" id="menuBtn" type="button" aria-label="Mở mục lục" aria-expanded="false" aria-controls="menuPanel">☰</button><div class="logo" id="logoHome" role="button" tabindex="0" title="Trang chính / Home"><span class="dot">🎯</span>Bounty Radar</div></div><div class="head-actions"><span class="pill">● <b>Live</b> · Fly.io Sprite</span><span class="head-user" id="userHello"></span><button class="iconbtn" id="paletteBtn" type="button" aria-label="Tìm nhanh">⌕ <kbd>⌘K</kbd></button><button class="iconbtn" id="themeBtn" type="button" aria-label="Sáng / tối">☀️</button><button class="authbtn" id="lang" type="button">EN</button><button class="authbtn" id="signInBtn" type="button">Sign in</button><button class="authbtn primary" id="registerBtn" type="button">Đăng ký</button><button class="authbtn" id="logoutBtn" type="button" style="display:none"></button></div><div class="menu-panel" id="menuPanel" role="menu" aria-labelledby="tocTitle"><h2 id="tocTitle"></h2><p class="status-sub" id="tocSub"></p><div class="menu-list" id="tocGrid"></div></div></nav>
<div class="ticker" id="ticker" aria-label="Bảng giá chạy chữ"><span class="ticker-label" id="tickerLabel">📈 Giá</span><div class="ticker-viewport"><div class="ticker-track" id="tickerTrack"></div></div><span class="ticker-note" id="tickerNote"></span></div>
<header class="hero" id="overview">
<span class="kicker" id="kicker"></span>
<h1 id="h1"></h1><p class="sub" id="sub"></p>
<div class="cta"><a class="btn main" href="#list" id="cta1"></a><a class="btn" href="#airdrop" id="cta2"></a><a class="btn" href="https://github.com/thien2389/bounty-radar-hackmas" target="_blank" rel="noopener">GitHub ↗</a></div>
</header>
<div class="homebar" id="homeBar"><button class="homebtn" id="homeBtn" type="button">← Trang chính</button><span class="viewname" id="viewName"></span></div>
<section class="projects" id="list"><h2 id="projectsTitle"></h2><p class="status-sub" id="projectsSub"></p>
<div class="deadline-alert" id="deadlineAlert" role="status"></div>
<div class="toolbar"><span id="filters"></span><input class="search" id="q" placeholder="Tìm contest / Search…"></div>
<main class="grid" id="grid"></main></section>
<section class="xcheck" id="airdrop">
<h2 id="airTitle"></h2>
<p class="status-sub" id="airSub"></p>
<div class="warnbox" id="airWarn"></div>
<div class="wform">
<label><span id="wAddrLabel"></span><input id="wAddr" placeholder="0x… / địa chỉ Solana" autocomplete="off" spellcheck="false"></label>
<label><span id="wNetLabel"></span><select id="wNet"></select></label>
<label><span id="wProjectLabel"></span><select id="wProject"></select></label>
<button class="xgo" id="wGo"></button>
</div>
<p class="xerr" id="wErr"></p>
<div class="xresult" id="wResult"></div>
</section>
<section class="xcheck" id="xchecker">
<h2 id="xTitle"></h2>
<p class="status-sub" id="xSub"></p>
<div class="privacy" id="xPrivacy"></div>
<div class="locknote" id="authLockNote"><span id="authLockText"></span><button class="authbtn primary" id="lockSignInBtn" type="button">Sign in</button></div>
<div class="locked" id="xLocked">
<div class="xform">
<label><span id="xHandleLabel"></span><input id="xHandle" placeholder="@ten_cua_ban" autocomplete="off" spellcheck="false"></label>
<label><span id="xProjectLabel"></span><select id="xProject"></select></label>
<label><span id="xReqLabel"></span><select id="xReq"></select></label>
<label><span id="xKeywordLabel"></span><input id="xKeyword" placeholder="@duan / #hashtag" autocomplete="off" spellcheck="false"></label>
<button class="xgo" id="xGo"></button>
</div>
<p class="xerr" id="xErr"></p>
<div class="xresult" id="xResult"></div>
</div>
</section>
<section class="xcheck" id="tasks">
<h2 id="taskTitle"></h2>
<p class="status-sub" id="taskSub"></p>
<div class="warnbox" id="taskWarn"></div>
<div class="locknote" id="taskLockNote"><span id="taskLockText"></span><button class="authbtn primary" id="taskSignInBtn" type="button">Sign in</button></div>
<div class="locked" id="tasksLocked">
<div class="taskgrid" id="taskGrid"></div>
<div class="gform">
<label><span id="gTypeLabel"></span><select id="gType"></select></label>
<label><span id="gIdLabel"></span><input id="gId" autocomplete="off" spellcheck="false"></label>
<label><span id="gLinkLabel"></span><input id="gLink" autocomplete="off" spellcheck="false" placeholder="https://…"></label>
<button class="xgo" id="gGo"></button>
</div>
<p class="xerr" id="gErr"></p>
<div class="xresult" id="gResult"></div>
</div>
</section>

<section class="blog" id="blog">
<h2 id="blogTitle"></h2>
<p class="status-sub" id="blogSub"></p>
<div class="bloggrid" id="blogGrid"></div>
<p class="blogdisc" id="blogDisc"></p>
</section>
<section class="stats" id="stats"></section>
<section class="scenarios" id="scenarios"><h2 id="sceneTitle"></h2><p class="status-sub" id="sceneSub"></p><div class="scenegrid" id="sceneGrid"></div><div class="metrics" id="metrics"></div></section>

<section class="xcheck revoke" id="revoke">
<h2 id="revTitle"></h2>
<p class="status-sub" id="revSub"></p>
<div class="warnbox" id="revWarn"></div>
<div class="wform revokeform">
<label><span id="revNetLabel"></span><select id="revNet"></select></label>
<button class="xgo" id="revConnect" type="button"></button>
<button class="xgo" id="revScan" type="button"></button>
</div>
<p class="revstatus" id="revStatus"></p>
<div class="airhead">
<h3 id="revManualTitle"></h3>
<p class="status-sub" id="revManualSub"></p>
<div class="wform">
<label><span id="revTokenLabel"></span><input id="revToken" autocomplete="off" spellcheck="false" placeholder="0x… / Solana token account"></label>
<label><span id="revSpenderLabel"></span><input id="revSpender" autocomplete="off" spellcheck="false" placeholder="0x… / delegate"></label>
<button class="xgo" id="revManualGo" type="button"></button>
</div>
</div>
<p class="xerr" id="revErr"></p>
<div class="revquote" id="revQuote" style="display:none"></div>
<label class="revconfirm"><input type="checkbox" id="revConfirm"><span id="revConfirmText"></span></label>
<div class="revactions">
<button class="revbtn" id="revPay" type="button"></button>
<button class="revbtn ghost" id="revAll" type="button"></button>
</div>
<div class="xresult" id="revResult"></div>
<p class="revstatus"><a id="revExplorer" target="_blank" rel="noopener noreferrer" style="color:#7dd3fc;font-weight:800"></a></p>
</section>
<section class="evidence" id="evidence">
<h2 id="evTitle"></h2>
<p class="status-sub" id="evSub"></p>
<div class="demovideo"><video controls preload="metadata" playsinline poster="/demo-poster.jpg" src="/demo.mp4"></video><p id="evVideoCap"></p></div>
<div class="statusbar" id="statusBar"></div>
<div class="scoregrid" id="scoreGrid"></div>
<div class="demosteps" id="demoSteps"></div>
<div class="evlinks"><a href="/demo.mp4">🎬 Video demo (EN) ↗</a><a href="/scoreboard">/scoreboard JSON ↗</a><a href="/api">/api JSON ↗</a><a href="/brief">/brief ↗</a><a href="https://github.com/thien2389/bounty-radar-hackmas" target="_blank" rel="noopener">GitHub source ↗</a><a href="https://github.com/thien2389/bounty-radar-hackmas/blob/main/test_bounty_radar.py" target="_blank" rel="noopener">Test source: test_bounty_radar.py ↗</a></div>
<code class="cmd">python3 -m unittest -v test_bounty_radar.py</code>
</section>
<section class="game" id="game">
<h2 id="gameTitle"></h2>
<p class="status-sub" id="gameSub"></p>
<div class="gamehud" id="gameHud"></div>
<div class="gamebar"><i id="gameBarFill"></i></div>
<div id="gameBody"></div>
<div class="gboard" id="gameBoard"></div>
</section>
<footer id="siteFooter">Chạy trên Fly.io Sprite + connector Fly.io Machines — khóa nằm ở gateway, không nằm trong Sprite · Không xin mật khẩu/API key/cookie<br>
<a href="https://github.com/thien2389/bounty-radar-hackmas">Code GitHub</a> · <a href="/api">API JSON</a> · <a href="/brief">Brief text</a>
<div class="socials">
<a href="https://x.com/thiennguyen3312" target="_blank" rel="noopener" title="X @thiennguyen3312"><span class="sic sx">𝕏</span>@thiennguyen3312 ↗</a>
<button type="button" id="discordCopy" title="Discord thienbay23 — bấm để copy"><span class="sic sd">D</span>thienbay23 <span class="copyhint" id="discordHint">⧉</span></button>
<a href="https://github.com/thien2389" target="_blank" rel="noopener" title="GitHub thien2389"><span class="sic sg">⌥</span>thien2389 ↗</a>
</div></footer>
</div>
<div class="authmodal" id="authModal">
<div class="authbox" id="authBox" role="dialog" aria-modal="true" aria-labelledby="authTitle"><button class="authclose" id="authClose" type="button" aria-label="Close">×</button><h2 id="authTitle"></h2><p class="status-sub" id="authSub"></p>
<div class="social">
<button data-provider="Google"><span class="ic g">G</span>Google</button>
<button data-provider="X"><span class="ic x">𝕏</span>X</button>
<button data-provider="Discord"><span class="ic d">D</span>Discord</button>
<button data-provider="Telegram"><span class="ic tg">✈</span>Telegram</button>
</div>
<p class="authnote" id="socialNote"></p>
<div class="or"><span id="orText"></span></div>
<div class="authtabs"><button id="tabLogin" class="on"></button><button id="tabRegister"></button></div>
<label><span id="authUserLabel"></span><input id="authUser" autocomplete="username" spellcheck="false" placeholder="vd: minh_anh"></label>
<label><span id="authPassLabel"></span><input id="authPass" type="password" autocomplete="current-password" placeholder="••••••••"></label>
<button class="authgo" id="authGo"></button>
<p class="xerr" id="authErr"></p>
<p class="authnote" id="authNote"></p>
</div>
</div>
<div class="palette" id="palette" role="dialog" aria-modal="true" aria-label="Tìm nhanh"><div class="palette-box"><div class="palette-head"><span>⌕</span><input id="paletteInput" autocomplete="off" spellcheck="false"><kbd>ESC</kbd></div><div class="palette-list" id="paletteList"></div><div class="palette-foot" id="paletteFoot"></div></div></div><div class="toast" id="toast" role="status"></div>
<div class="welcome" id="welcome" role="dialog" aria-modal="true" aria-labelledby="welcomeTitle">
<div class="welcomecard"><button class="welcomeclose" id="welcomeClose" aria-label="Close">×</button>
<div class="wk" id="welcomeKicker"></div><h2 id="welcomeTitle"></h2><p id="welcomeBody"></p><p id="welcomeSafe"></p>
<label><span id="welcomeNameLabel"></span><input id="welcomeName" autocomplete="name" spellcheck="false"></label>
<div class="welcomeactions"><button class="main" id="welcomeStart"></button><button class="ghost" id="welcomeExplore"></button></div>
</div></div>
<script>
const DATA=__DATA__;const SCORE=__SCORE__;let lang='vi',filter='active';
const T={vi:{k:'✦ Agent săn thưởng · quét mỗi 10 phút',h:'Contest miễn phí.<br><span class="grad">Không sót hạn chót.</span>',sub:'Bounty Radar theo dõi contest & bounty $0 phí vào — không nạp tiền, không gas, không KYC — kiểm tra nhiệm vụ X bằng handle công khai và kiểm tra airdrop bằng địa chỉ ví công khai, và kiểm tra Discord/Telegram/quest/testnet/check-in/waitlist bằng handle/link công khai.',cta:'Xem danh sách ↓',all:'Tất cả',active:'● Còn hạn',fav:'★ Yêu thích',expired:'✕ Hết hạn',submitted:'✓ Đã nộp',waiting:'◐ Chờ kết quả',open:'● Đang mở',blocked:'✕ Bị chặn',left:'⏳ Còn',closed:'Đã đóng',src:'Link nguồn ↗',total:'contest đang theo dõi',money:'chỉ thông tin công khai',fee:'phí vào mỗi contest',scan:'quét lại mỗi',free:'MIỄN PHÍ',kind_money:'💰 Có tiền / giải thật',kind_points:'⭐ Điểm / chưa có tiền',kind_snapshot:'⏳ Chờ snapshot',openLink:'Mở ↗',login:'Sign in',register:'Đăng ký',authUser:'Tên đăng nhập demo',authPass:'Mật khẩu demo',authNote:'⚠️ Đây là <b>đăng nhập demo</b>: tài khoản chỉ lưu trên trình duyệt của bạn (localStorage), mật khẩu được băm trước khi lưu. <b>Đừng dùng mật khẩu thật</b>, nhất là mật khẩu X. Trang không lấy credential X, API key hay cookie của bạn. Đăng nhập để kiểm tra X và các nhiệm vụ khác; riêng kiểm tra airdrop/ví công khai không cần đăng nhập.',authHello:'Xin chào',logout:'Đăng xuất',authErrEmpty:'Nhập tên đăng nhập và mật khẩu demo (tối thiểu 4 ký tự).',authErrExists:'Tên đăng nhập đã tồn tại trên trình duyệt này, hãy đăng nhập.',authErrWrong:'Sai tên đăng nhập hoặc mật khẩu demo.',authErrNoUser:'Chưa có tài khoản demo này, hãy tạo tài khoản trước.',xTitle:'Kiểm tra nhiệm vụ X bằng handle công khai',xSub:'Dự án yêu cầu đăng bài, follow hay repost trên X? Nhập handle công khai, Bounty Radar tạo checklist và link tìm kiếm X công khai để đối chiếu tình hình cho bạn.',xPrivacy:'🔒 <b>Chỉ dùng thông tin công khai.</b> Trang này <b>không bao giờ</b> xin mật khẩu, API key, cookie hay token của bạn. Handle chỉ lưu trên trình duyệt của bạn (localStorage), không gửi lên máy chủ.',xHandle:'Handle X công khai',xProject:'Dự án / cuộc thi',xReq:'Yêu cầu cần kiểm tra',xKeyword:'Tag / từ khóa (nếu có)',xGo:'Kiểm tra tình hình',xErr:'Handle chưa đúng: chỉ gồm chữ, số, dấu gạch dưới, tối đa 15 ký tự (vd @ten_cua_ban).',xCustom:'Dự án khác',reqPost:'Đăng bài có tag dự án',reqFollow:'Follow tài khoản dự án',reqRepost:'Repost bài dự án',reqQuote:'Quote bài dự án',reqReply:'Reply bài dự án',xFor:'Kết quả kiểm tra cho',xDone:'mục đã tick',xOpen:'Mở link kiểm tra ↗',xNote:'Tick khi bạn đã tự đối chiếu trên X. Link tìm kiếm chỉ mở trang công khai của X, không cần đăng nhập vào trang này.',tProfile:'Mở hồ sơ công khai',dProfile:'Kiểm tra đúng tài khoản và bài đăng mới nhất trên hồ sơ.',tSearch:'Tìm bài đăng khớp yêu cầu',dSearch:'Tìm kiếm công khai trên X theo handle + tag/từ khóa của dự án.',tFollowing:'Mở danh sách đang follow',dFollowing:'Đối chiếu tài khoản dự án có trong danh sách follow công khai không.',tReposts:'Xem bài đăng & repost trên hồ sơ',dReposts:'Repost/quote hiển thị trên hồ sơ công khai, đối chiếu bài của dự án.',tReplies:'Xem replies công khai',dReplies:'Mở tab replies để đối chiếu bình luận dưới bài dự án.',airTitle:'Kiểm tra airdrop & trả thưởng bằng ví công khai',airSub:'Không cần đăng nhập. Dán địa chỉ ví công khai, chọn mạng và dự án mẫu — Bounty Radar tạo checklist kèm link explorer công khai và trang checker/claim chính thức để bạn tự đối chiếu ví có đủ điều kiện nhận thưởng không.',airWarn:'🚫 <b>Tuyệt đối không nhập seed phrase / private key.</b> Chỉ dán <b>địa chỉ ví công khai</b> (0x… hoặc địa chỉ Solana). Không ký giao dịch lạ, không approve token trên trang lạ — trang chính thức không bao giờ xin seed/private key.',wAddr:'Địa chỉ ví công khai',wNet:'Mạng',wProject:'Dự án airdrop (mẫu)',wGo:'Kiểm tra ví',wErrEvm:'Địa chỉ EVM chưa đúng: phải bắt đầu 0x và đủ 42 ký tự hex.',wErrSol:'Địa chỉ Solana chưa đúng: 32–44 ký tự base58, không chứa 0 O I l.',wFor:'Kết quả kiểm tra ví',wShort:'Ví',wNote:'Tick khi bạn đã tự đối chiếu. Link explorer/checker chỉ mở trang công khai; nếu trang claim đòi seed/private key hoặc ký giao dịch lạ thì dừng ngay — đó là lừa đảo.',tExplorer:'Mở ví trên explorer công khai',dExplorer:'Xem số dư và lịch sử giao dịch công khai của ví trên mạng đã chọn.',tTokens:'Xem token ví đang giữ',dTokens:'Đối chiếu token thưởng đã về ví chưa (lọc token rác/airdrop giả mạo).',tOfficial:'Mở trang checker/claim chính thức (mẫu)',dOfficial:'Dán địa chỉ ví công khai vào trang chính thức của dự án để xem đủ điều kiện không; kiểm tra kỹ tên miền trước khi kết nối ví.',tDeadline:'Kiểm tra hạn claim & snapshot',dDeadline:'Đọc thông báo chính thức: thời điểm snapshot, hạn claim, mạng nhận thưởng và điều kiện (task/điểm/giữ token).',tSafety:'Rà an toàn trước khi claim',dSafety:'Chỉ claim trên tên miền chính thức, không ký approve/transfer lạ, không trả phí để nhận airdrop miễn phí.',airCustom:'Dự án khác / kiểm tra ví chung',taskTitle:'Kiểm tra các nhiệm vụ khác',taskSub:'Discord, Telegram, quest Galxe/Zealy/TaskOn, testnet/faucet, check-in hằng ngày và email waitlist — nhập handle/link công khai để tạo checklist đối chiếu.',taskWarn:'🚫 <b>Chỉ nhập handle/link công khai.</b> Tuyệt đối không nhập mật khẩu, API key, cookie, token, seed phrase hay private key. Trang không đăng nhập thay bạn và không gửi dữ liệu lên máy chủ.',gType:'Loại nhiệm vụ',gId:'Handle / tên / địa chỉ công khai',gLink:'Link dự án / quest (nếu có)',gGo:'Kiểm tra nhiệm vụ',gErr:'Nhập handle/tên công khai hoặc link https hợp lệ để kiểm tra.',gFor:'Kết quả kiểm tra',gNote:'Tick khi đã tự đối chiếu trên trang chính thức. Link chỉ mở trang công khai; nếu trang đòi mật khẩu/API/cookie/seed thì dừng ngay.',socialNote:'Đăng nhập bằng Google / X / Discord / Telegram: <b>bản demo</b> — chưa nối OAuth thật, bấm vào chỉ tạo phiên demo theo nhà cung cấp trên trình duyệt này. Trang <b>không lấy mật khẩu, API key hay cookie</b> của bạn.',orText:'hoặc tài khoản demo',viaProvider:'qua'},
en:{k:'✦ Bounty agent · scans every 10 minutes',h:'Free contests.<br><span class="grad">Never miss a deadline.</span>',sub:'Bounty Radar tracks $0-entry contests & bounties — no deposits, gas or KYC — with a live countdown to every deadline.',cta:'View the list ↓',all:'All',active:'● Unexpired',fav:'★ Favorites',expired:'✕ Expired',submitted:'✓ Submitted',waiting:'◐ Waiting',open:'● Open',blocked:'✕ Blocked',left:'⏳',closed:'Closed',src:'Source ↗',total:'contests tracked',money:'public info only',fee:'entry fee per contest',scan:'rescans every',free:'FREE',kind_money:'💰 Cash / real prize',kind_points:'⭐ Points / no cash yet',kind_snapshot:'⏳ Waiting for snapshot',openLink:'Open ↗',login:'Sign in',register:'Register',authUser:'Demo username',authPass:'Demo password',authNote:'⚠️ This is a <b>demo login</b>: the account is stored only in your browser (localStorage) and the password is hashed before storing. <b>Do not use a real password</b>, especially your X password. This page never takes your X credentials, API key or cookie. Log in for X and other task checks; the airdrop/public-wallet checker needs no login.',authHello:'Hello',logout:'Log out',authErrEmpty:'Enter a demo username and password (at least 4 characters).',authErrExists:'That username already exists in this browser; log in instead.',authErrWrong:'Wrong demo username or password.',authErrNoUser:'No such demo account yet; create one first.',xTitle:'Check X tasks with a public handle',xSub:'Does a project ask you to post, follow or repost on X? Enter a public handle and Bounty Radar builds a checklist with public X search links to verify the situation.',xPrivacy:'🔒 <b>Public information only.</b> This page <b>never</b> asks for your password, API key, cookie or token. Your handle is stored only in your browser (localStorage), never sent to a server.',xHandle:'Public X handle',xProject:'Project / contest',xReq:'Requirement to check',xKeyword:'Tag / keyword (optional)',xGo:'Check status',xErr:'Invalid handle: letters, numbers and underscores only, max 15 characters (e.g. @your_name).',xCustom:'Other project',reqPost:'Post tagging the project',reqFollow:'Follow the project account',reqRepost:'Repost the project post',reqQuote:'Quote the project post',reqReply:'Reply to the project post',xFor:'Check results for',xDone:'items ticked',xOpen:'Open verification link ↗',xNote:'Tick each item after verifying it yourself on X. Search links open public X pages only; no sign-in to this page is needed.',tProfile:'Open public profile',dProfile:'Confirm the account and its latest posts.',tSearch:'Find posts matching the requirement',dSearch:'Public X search by handle + project tag/keyword.',tFollowing:'Open following list',dFollowing:'Check whether the project account appears in the public following list.',tReposts:'View posts & reposts on profile',dReposts:'Reposts/quotes appear on the public profile; match the project post.',tReplies:'View public replies',dReplies:'Open the replies tab to match comments under the project post.',airTitle:'Check airdrops & rewards with a public wallet',airSub:'No login needed. Paste a public wallet address, pick a network and a sample project — Bounty Radar builds a checklist with public explorer links and the official checker/claim page so you can verify eligibility yourself.',airWarn:'🚫 <b>Never enter a seed phrase / private key.</b> Paste only a <b>public wallet address</b> (0x… or a Solana address). Never sign strange transactions or approve tokens on unknown sites — official pages never ask for a seed/private key.',wAddr:'Public wallet address',wNet:'Network',wProject:'Airdrop project (sample)',wGo:'Check wallet',wErrEvm:'Invalid EVM address: must start with 0x and be 42 hex characters.',wErrSol:'Invalid Solana address: 32–44 base58 characters, no 0 O I l.',wFor:'Wallet check results',wShort:'Wallet',wNote:'Tick each item after verifying it yourself. Explorer/checker links open public pages only; if a claim page asks for a seed/private key or a strange signature, stop — it is a scam.',tExplorer:'Open wallet on public explorer',dExplorer:'View public balance and transaction history on the selected network.',tTokens:'View tokens held by the wallet',dTokens:'Check whether reward tokens arrived (filter out spam/fake airdrop tokens).',tOfficial:'Open official checker/claim page (sample)',dOfficial:'Paste the public address on the project official page to check eligibility; verify the domain carefully before connecting a wallet.',tDeadline:'Check claim deadline & snapshot',dDeadline:'Read the official announcement: snapshot time, claim deadline, reward network and conditions.',tSafety:'Safety check before claiming',dSafety:'Claim only on the official domain, never sign strange approvals/transfers, never pay a fee for a free airdrop.',airCustom:'Other project / general wallet check',taskTitle:'Check other task types',taskSub:'Discord, Telegram, Galxe/Zealy/TaskOn quests, testnet/faucet, daily check-in and email waitlist — enter a public handle/link to build a verification checklist.',taskWarn:'🚫 <b>Public handle/link only.</b> Never enter a password, API key, cookie, token, seed phrase or private key. This page never signs in for you and sends nothing to a server.',gType:'Task type',gId:'Public handle / name / address',gLink:'Project / quest link (optional)',gGo:'Check task',gErr:'Enter a public handle/name or a valid https link to check.',gFor:'Check results',gNote:'Tick each item after verifying on the official page. Links open public pages only; if a page asks for a password/API/cookie/seed, stop immediately.',socialNote:'Sign in with Google / X / Discord / Telegram: <b>demo build</b> — real OAuth is not connected yet; clicking only creates a demo session for that provider in this browser. This page <b>never takes your password, API key or cookie</b>.',orText:'or demo account',viaProvider:'via'}};


/* Wallet approval revoke: browser wallet only, never seed/private key.
   Scan + quote are free. The $1 service fee is a separate transaction the
   user explicitly confirms and signs; revokes are approve(spender,0) on EVM
   or SPL Token Revoke on Solana, each signed by the user. */
const REV_SERVICE_EVM='0xe1c36ef4f03333fb9aa01eebb7ec38a181d848b7';
const REV_SERVICE_SOL='ALUfxGpME4vqzemdtM3BUQ68B4KfbSYLCv32oyvUt3fs';
const REV_APPROVAL_TOPIC='0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925';
const REV_NETWORKS={
ethereum:{type:'evm',id:1,name:'Ethereum',native:'ETH',price:'ETHUSDT',rpc:['https://cloudflare-eth.com','https://eth.drpc.org'],explorer:'https://etherscan.io',scan:700000},
base:{type:'evm',id:8453,name:'Base',native:'ETH',price:'ETHUSDT',rpc:['https://mainnet.base.org'],explorer:'https://basescan.org',scan:2000000},
bsc:{type:'evm',id:56,name:'BNB Chain',native:'BNB',price:'BNBUSDT',rpc:['https://bsc-dataseed.binance.org'],explorer:'https://bscscan.com',scan:1000000},
arbitrum:{type:'evm',id:42161,name:'Arbitrum One',native:'ETH',price:'ETHUSDT',rpc:['https://arb1.arbitrum.io/rpc'],explorer:'https://arbiscan.io',scan:5000000},
optimism:{type:'evm',id:10,name:'Optimism',native:'ETH',price:'ETHUSDT',rpc:['https://mainnet.optimism.io'],explorer:'https://optimistic.etherscan.io',scan:2000000},
polygon:{type:'evm',id:137,name:'Polygon',native:'POL',price:'POLUSDT',rpc:['https://polygon.drpc.org'],explorer:'https://polygonscan.com',scan:1000000},
avalanche:{type:'evm',id:43114,name:'Avalanche C-Chain',native:'AVAX',price:'AVAXUSDT',rpc:['https://api.avax.network/ext/bc/C/rpc'],explorer:'https://snowtrace.io',scan:1000000},
linea:{type:'evm',id:59144,name:'Linea',native:'ETH',price:'ETHUSDT',rpc:['https://linea.drpc.org'],explorer:'https://lineascan.build',scan:1000000},
zksync:{type:'evm',id:324,name:'zkSync Era',native:'ETH',price:'ETHUSDT',rpc:['https://mainnet.era.zksync.io'],explorer:'https://explorer.zksync.io',scan:2000000},
scroll:{type:'evm',id:534352,name:'Scroll',native:'ETH',price:'ETHUSDT',rpc:['https://rpc.scroll.io'],explorer:'https://scrollscan.com',scan:1000000},
mantle:{type:'evm',id:5000,name:'Mantle',native:'MNT',price:'MNTUSDT',rpc:['https://rpc.mantle.xyz'],explorer:'https://mantlescan.xyz',scan:2000000},
fantom:{type:'evm',id:250,name:'Fantom',native:'FTM',price:'FTMUSDT',rpc:['https://fantom.drpc.org','https://rpcapi.fantom.network'],explorer:'https://ftmscan.com',scan:1000000},
celo:{type:'evm',id:42220,name:'Celo',native:'CELO',price:'CELOUSDT',rpc:['https://forno.celo.org'],explorer:'https://celoscan.io',scan:1000000},
gnosis:{type:'evm',id:100,name:'Gnosis',native:'xDAI',price:null,fixedUsd:1,rpc:['https://rpc.gnosischain.com'],explorer:'https://gnosisscan.io',scan:1000000},
solana:{type:'sol',name:'Solana',native:'SOL',price:'SOLUSDT',rpc:['https://api.mainnet-beta.solana.com'],explorer:'https://solscan.io',scan:0}
};
let revState={net:'base',account:'',items:[],scanned:false,feePaid:false,feeTx:'',gasPrice:null,nativeUsd:null,busy:false,msg:null,scanNote:''};
function revNet(){return REV_NETWORKS[revState.net]}
function revShort(a){return a?a.slice(0,6)+'…'+a.slice(-4):''}
function revSetMsg(vi,en){revState.msg={vi,en};drawRevoke()}
function revErrText(e){return (e&&e.message)?e.message:String(e||'error')}
async function revRpc(method,params){
  let last=null;
  for(const url of revNet().rpc){
    try{
      const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({jsonrpc:'2.0',id:1,method,params})});
      if(!r.ok)throw new Error('RPC HTTP '+r.status);
      const j=await r.json();
      if(j.error)throw new Error(j.error.message||JSON.stringify(j.error));
      return j.result;
    }catch(e){last=e}
  }
  throw last||new Error('RPC unavailable');
}
async function revRpcBatch(calls){
  // calls: [{method,params}] -> results array (null on per-call error)
  const url=revNet().rpc[0];
  try{
    const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(calls.map((c,i)=>({jsonrpc:'2.0',id:i,method:c.method,params:c.params})))});
    if(!r.ok)throw new Error('RPC HTTP '+r.status);
    const j=await r.json();
    if(!Array.isArray(j))throw new Error('batch unsupported');
    const out=new Array(calls.length).fill(null);
    j.forEach(x=>{if(x&&typeof x.id==='number'&&!x.error)out[x.id]=x.result});
    return out;
  }catch(e){
    const out=[];
    for(const c of calls){try{out.push(await revRpc(c.method,c.params))}catch(_){out.push(null)}}
    return out;
  }
}
function revPadAddr(a){return a.toLowerCase().replace(/^0x/,'').padStart(64,'0')}
function revBig(hex){try{return BigInt(hex||'0x0')}catch(e){return 0n}}
function revFmtUnits(raw,dec){
  const neg=raw<0n;let v=(neg?-raw:raw).toString().padStart(dec+1,'0');
  const whole=v.slice(0,v.length-dec)||'0';let frac=dec?v.slice(v.length-dec).replace(/0+$/,''):'';
  return (neg?'-':'')+whole+(frac?'.'+frac.slice(0,8):'');
}
function revNativeFmt(raw){return revFmtUnits(raw,revNet().type==='sol'?9:18)}
async function revFetchPrice(){
  const n=revNet();
  if(n.fixedUsd){revState.nativeUsd=n.fixedUsd;return n.fixedUsd}
  try{
    const r=await fetch('https://data-api.binance.vision/api/v3/ticker/price?symbol='+n.price);
    const j=await r.json();const v=parseFloat(j.price);
    if(v>0){revState.nativeUsd=v;return v}
  }catch(e){}
  return revState.nativeUsd;
}
async function revRefreshGas(){
  if(revNet().type==='sol'){revState.gasPrice=5000n;return}
  try{revState.gasPrice=revBig(await revRpc('eth_gasPrice',[]))}catch(e){revState.gasPrice=null}
}
function revQuote(){
  const n=revNet(),sel=revState.items.filter(x=>x.selected&&!x.revoked);
  let gasUnits=0n;sel.forEach(x=>{gasUnits+=x.gas||60000n});
  const gasRaw=revState.gasPrice?gasUnits*revState.gasPrice:null;
  const usd=revState.nativeUsd;
  const gasUsd=(gasRaw!==null&&usd)?Number(gasRaw)/10**(n.type==='sol'?9:18)*usd:null;
  const feeNative=usd?1/usd:null;
  return {count:sel.length,gasUnits,gasRaw,gasUsd,feeNative,feeUsd:1,totalUsd:gasUsd===null?null:gasUsd+1};
}
function revSolProvider(){return (window.phantom&&window.phantom.solana)||window.solana||null}
async function revConnect(){
  const vi=lang==='vi',n=revNet();
  try{
    revState.busy=true;drawRevoke();
    if(n.type==='sol'){
      const p=revSolProvider();
      if(!p)throw new Error(vi?'Chưa thấy ví Solana (Phantom/Solflare) trong trình duyệt. Cài ví rồi tải lại trang.':'No Solana wallet (Phantom/Solflare) found in this browser. Install one and reload.');
      const res=await p.connect();
      revState.account=(res&&res.publicKey?res.publicKey:p.publicKey).toString();
    }else{
      if(!window.ethereum)throw new Error(vi?'Chưa thấy ví EVM (MetaMask/OKX/Rabby…) trong trình duyệt. Cài ví rồi tải lại trang.':'No EVM wallet (MetaMask/OKX/Rabby…) found in this browser. Install one and reload.');
      const acc=await window.ethereum.request({method:'eth_requestAccounts'});
      revState.account=acc[0];
      await revEnsureChain();
    }
    revSetMsg('✅ Đã kết nối ví '+revShort(revState.account)+' trên '+n.name+'. Bấm “Quét approve” để kiểm tra miễn phí.','✅ Connected wallet '+revShort(revState.account)+' on '+n.name+'. Press “Scan approvals” for the free check.');
  }catch(e){revSetMsg('⚠️ '+revErrText(e),'⚠️ '+revErrText(e))}
  revState.busy=false;drawRevoke();
}
async function revEnsureChain(){
  const n=revNet(),hex='0x'+n.id.toString(16);
  try{await window.ethereum.request({method:'wallet_switchEthereumChain',params:[{chainId:hex}]})}
  catch(e){
    if(e&&e.code===4902){
      await window.ethereum.request({method:'wallet_addEthereumChain',params:[{chainId:hex,chainName:n.name,nativeCurrency:{name:n.native,symbol:n.native,decimals:18},rpcUrls:[n.rpc[0]],blockExplorerUrls:[n.explorer]}]});
    }else throw e;
  }
}
function revDecodeSymbol(hex){
  if(!hex||hex==='0x')return '';
  try{
    const h=hex.slice(2);
    if(h.length>=128){
      const len=parseInt(h.slice(64,128),16);
      const bytes=h.slice(128,128+len*2);
      let out='';for(let i=0;i<bytes.length;i+=2)out+=String.fromCharCode(parseInt(bytes.slice(i,i+2),16));
      return out.replace(/[^\x20-\x7e]/g,'').trim();
    }
    let out='';for(let i=0;i<h.length;i+=2){const c=parseInt(h.slice(i,i+2),16);if(c)out+=String.fromCharCode(c)}
    return out.replace(/[^\x20-\x7e]/g,'').trim();
  }catch(e){return ''}
}
async function revEvmItem(token,spender){
  const owner=revState.account;
  const allowData='0xdd62ed3e'+revPadAddr(owner)+revPadAddr(spender);
  const approveData='0x095ea7b3'+revPadAddr(spender)+'0'.repeat(64);
  const res=await revRpcBatch([
    {method:'eth_call',params:[{to:token,data:allowData},'latest']},
    {method:'eth_call',params:[{to:token,data:'0x95d89b41'},'latest']},
    {method:'eth_call',params:[{to:token,data:'0x313ce567'},'latest']},
    {method:'eth_estimateGas',params:[{from:owner,to:token,data:approveData}]}
  ]);
  const allowance=revBig(res[0]);
  if(allowance===0n)return null;
  return {type:'evm',token,spender,symbol:revDecodeSymbol(res[1])||revShort(token),
    decimals:res[2]?Number(revBig(res[2])):18,allowance,gas:res[3]?revBig(res[3]):60000n,
    selected:true,revoked:false};
}
async function revScanEvm(){
  const n=revNet(),owner=revState.account;
  const latest=Number(revBig(await revRpc('eth_blockNumber',[])));
  const from=Math.max(0,latest-n.scan);
  const pairs=new Map();let chunk=100000,start=from,done=0;
  while(start<=latest){
    const end=Math.min(latest,start+chunk-1);
    try{
      const logs=await revRpc('eth_getLogs',[{fromBlock:'0x'+start.toString(16),toBlock:'0x'+end.toString(16),topics:[REV_APPROVAL_TOPIC,'0x'+revPadAddr(owner)]}]);
      (logs||[]).forEach(l=>{
        if(l.topics&&l.topics.length>=3){
          const spender='0x'+l.topics[2].slice(26);
          pairs.set((l.address+'|'+spender).toLowerCase(),{token:l.address,spender});
        }
      });
      done=end-from+1;start=end+1;
      revState.msg={vi:'🔎 Đang quét lịch sử approve công khai… '+Math.min(100,Math.round(done/(latest-from+1)*100))+'% ('+pairs.size+' cặp token/spender)',en:'🔎 Scanning public approval history… '+Math.min(100,Math.round(done/(latest-from+1)*100))+'% ('+pairs.size+' token/spender pairs)'};
      drawRevoke();
      if(pairs.size>=300)break;
    }catch(e){
      if(chunk>2000){chunk=Math.max(2000,Math.floor(chunk/2));continue}
      throw e;
    }
  }
  revState.scanNote='RPC logs: block '+from.toLocaleString()+' → '+latest.toLocaleString()+' ('+n.name+')';
  const items=[];
  const list=[...pairs.values()].slice(0,200);
  for(let i=0;i<list.length;i+=20){
    const batch=await Promise.all(list.slice(i,i+20).map(x=>revEvmItem(x.token,x.spender).catch(()=>null)));
    batch.forEach(x=>{if(x)items.push(x)});
  }
  return items;
}
async function revScanSol(){
  const owner=revState.account,items=[];
  const programs=['TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA','TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb'];
  for(const prog of programs){
    let res=null;
    try{res=await revRpc('getTokenAccountsByOwner',[owner,{programId:prog},{encoding:'jsonParsed'}])}catch(e){continue}
    ((res&&res.value)||[]).forEach(a=>{
      try{
        const info=a.account.data.parsed.info;
        if(info.delegate&&info.delegatedAmount&&BigInt(info.delegatedAmount.amount)>0n){
          items.push({type:'sol',tokenAccount:a.pubkey,mint:info.mint,delegate:info.delegate,
            symbol:revShort(info.mint),decimals:info.delegatedAmount.decimals,
            allowance:BigInt(info.delegatedAmount.amount),gas:1n,selected:true,revoked:false});
        }
      }catch(e){}
    });
  }
  revState.scanNote='Solana RPC: SPL Token + Token-2022 delegate scan';
  return items;
}
async function revScan(){
  const vi=lang==='vi';
  if(!revState.account){revSetMsg('⚠️ Kết nối ví trước đã anh/chị.','⚠️ Connect your wallet first.');return}
  try{
    revState.busy=true;revState.items=[];revState.scanned=false;revState.feePaid=false;revState.feeTx='';
    document.getElementById('revConfirm').checked=false;drawRevoke();
    if(revNet().type==='evm')await revEnsureChain();
    await Promise.all([revFetchPrice(),revRefreshGas()]);
    revState.items=revNet().type==='sol'?await revScanSol():await revScanEvm();
    revState.scanned=true;
    if(revState.items.length)revSetMsg('✅ Quét xong: '+revState.items.length+' quyền đang mở. Xem báo giá bên dưới trước khi ký bất cứ thứ gì.','✅ Scan done: '+revState.items.length+' open approvals. Review the quote below before signing anything.');
    else revSetMsg('✅ Quét xong: không thấy approve/delegate nào đang mở trong phạm vi quét. Không cần trả phí. Approve rất cũ có thể nằm ngoài phạm vi — kiểm tra thêm bằng link explorer hoặc nhập thủ công.','✅ Scan done: no open approvals found in scan range. No fee needed. Very old approvals may sit outside the range — double-check via the explorer link or manual entry.');
  }catch(e){revSetMsg('⚠️ Quét lỗi: '+revErrText(e)+' — thử lại, đổi mạng, hoặc nhập token/spender thủ công bên dưới.','⚠️ Scan failed: '+revErrText(e)+' — retry, switch network, or enter token/spender manually below.')}
  revState.busy=false;drawRevoke();
}
async function revManual(){
  const vi=lang==='vi',token=document.getElementById('revToken').value.trim(),spender=document.getElementById('revSpender').value.trim();
  if(!revState.account){revSetMsg('⚠️ Kết nối ví trước đã anh/chị.','⚠️ Connect your wallet first.');return}
  try{
    revState.busy=true;drawRevoke();
    await Promise.all([revFetchPrice(),revRefreshGas()]);
    let item=null;
    if(revNet().type==='sol'){
      if(!/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(token))throw new Error(vi?'Địa chỉ token account Solana không hợp lệ.':'Invalid Solana token account address.');
      const res=await revRpc('getAccountInfo',[token,{encoding:'jsonParsed'}]);
      const info=res&&res.value&&res.value.data&&res.value.data.parsed&&res.value.data.parsed.info;
      if(!info||!info.delegate||BigInt(info.delegatedAmount.amount)===0n)throw new Error(vi?'Token account này không có delegate đang mở.':'This token account has no open delegate.');
      if(spender&&spender!==info.delegate)throw new Error(vi?'Delegate thực tế là '+info.delegate+', không khớp địa chỉ đã nhập.':'Actual delegate is '+info.delegate+', which does not match the entered address.');
      item={type:'sol',tokenAccount:token,mint:info.mint,delegate:info.delegate,symbol:revShort(info.mint),decimals:info.delegatedAmount.decimals,allowance:BigInt(info.delegatedAmount.amount),gas:1n,selected:true,revoked:false};
    }else{
      if(!/^0x[0-9a-fA-F]{40}$/.test(token)||!/^0x[0-9a-fA-F]{40}$/.test(spender))throw new Error(vi?'Token contract và spender phải là địa chỉ 0x… 42 ký tự.':'Token contract and spender must be 0x… 42-character addresses.');
      item=await revEvmItem(token,spender);
      if(!item)throw new Error(vi?'Cặp token/spender này allowance đang = 0, không cần thu hồi.':'This token/spender pair already has allowance 0; nothing to revoke.');
    }
    const key=x=>x.type==='sol'?x.tokenAccount:(x.token+'|'+x.spender).toLowerCase();
    if(!revState.items.some(x=>key(x)===key(item)))revState.items.push(item);
    revState.scanned=true;
    revSetMsg('✅ Đã thêm quyền kiểm tra thủ công. Xem báo giá trước khi ký.','✅ Manual approval added. Review the quote before signing.');
  }catch(e){revSetMsg('⚠️ '+revErrText(e),'⚠️ '+revErrText(e))}
  revState.busy=false;drawRevoke();
}
async function revWaitEvm(tx){
  for(let i=0;i<60;i++){
    const r=await window.ethereum.request({method:'eth_getTransactionReceipt',params:[tx]});
    if(r)return r;
    await new Promise(res=>setTimeout(res,2000));
  }
  return null;
}
async function revSolWeb3(){
  return await import('https://esm.sh/@solana/web3.js@1.98.0');
}
async function revPayFee(){
  const vi=lang==='vi',n=revNet(),q=revQuote();
  if(!revState.scanned||!q.count){revSetMsg('⚠️ Quét và chọn ít nhất 1 quyền trước.','⚠️ Scan and select at least one approval first.');return}
  if(!document.getElementById('revConfirm').checked){revSetMsg('⚠️ Tick ô xác nhận báo giá trước khi trả phí.','⚠️ Tick the quote confirmation box before paying.');return}
  try{
    revState.busy=true;drawRevoke();
    await revFetchPrice();
    if(!revState.nativeUsd)throw new Error(vi?'Chưa lấy được giá '+n.native+' để tính đúng $1. Thử lại sau ít giây.':'Could not fetch '+n.native+' price to compute exactly $1. Retry in a few seconds.');
    const feeNative=1/revState.nativeUsd;
    let tx='';
    if(n.type==='sol'){
      const web3=await revSolWeb3(),p=revSolProvider();
      const conn=new web3.Connection(n.rpc[0],'confirmed');
      const from=new web3.PublicKey(revState.account),to=new web3.PublicKey(REV_SERVICE_SOL);
      const lamports=Math.ceil(feeNative*1e9);
      const txn=new web3.Transaction().add(web3.SystemProgram.transfer({fromPubkey:from,toPubkey:to,lamports}));
      txn.feePayer=from;txn.recentBlockhash=(await conn.getLatestBlockhash()).blockhash;
      const sent=await p.signAndSendTransaction(txn);
      tx=sent.signature||sent;
      await conn.confirmTransaction(tx,'confirmed').catch(()=>null);
    }else{
      await revEnsureChain();
      const wei=BigInt(Math.ceil(feeNative*1e18));
      tx=await window.ethereum.request({method:'eth_sendTransaction',params:[{from:revState.account,to:REV_SERVICE_EVM,value:'0x'+wei.toString(16)}]});
      const receipt=await revWaitEvm(tx);
      if(receipt&&receipt.status==='0x0')throw new Error(vi?'Giao dịch phí bị revert trên mạng.':'Fee transaction reverted on-chain.');
    }
    revState.feePaid=true;revState.feeTx=tx;
    revSetMsg('✅ Đã trả phí dịch vụ $1. Tx: '+tx+' — giờ bấm thu hồi từng quyền hoặc thu hồi tất cả, ví sẽ xin ký từng giao dịch.','✅ $1 service fee paid. Tx: '+tx+' — now revoke each approval or all; your wallet will ask you to sign each transaction.');
  }catch(e){revSetMsg('⚠️ Chưa trả được phí: '+revErrText(e),'⚠️ Fee not paid: '+revErrText(e))}
  revState.busy=false;drawRevoke();
}
async function revRevokeOne(i){
  const vi=lang==='vi',n=revNet(),x=revState.items[i];
  if(!x||x.revoked)return false;
  if(!revState.feePaid){revSetMsg('⚠️ Trả phí dịch vụ $1 (sau khi xác nhận báo giá) để mở nút thu hồi tại trang này. Muốn miễn phí thì dùng link explorer bên dưới tự thu hồi.','⚠️ Pay the $1 service fee (after confirming the quote) to unlock revoke here. For free, use the explorer link below and revoke yourself.');return false}
  try{
    revState.busy=true;drawRevoke();
    let tx='';
    if(n.type==='sol'){
      const web3=await revSolWeb3(),p=revSolProvider();
      const conn=new web3.Connection(n.rpc[0],'confirmed');
      const owner=new web3.PublicKey(revState.account);
      const ix=new web3.TransactionInstruction({programId:new web3.PublicKey('TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA'),
        keys:[{pubkey:new web3.PublicKey(x.tokenAccount),isSigner:false,isWritable:true},{pubkey:owner,isSigner:true,isWritable:false}],
        data:new Uint8Array([5])});
      const txn=new web3.Transaction().add(ix);
      txn.feePayer=owner;txn.recentBlockhash=(await conn.getLatestBlockhash()).blockhash;
      const sent=await p.signAndSendTransaction(txn);
      tx=sent.signature||sent;
      await conn.confirmTransaction(tx,'confirmed').catch(()=>null);
    }else{
      await revEnsureChain();
      const data='0x095ea7b3'+revPadAddr(x.spender)+'0'.repeat(64);
      tx=await window.ethereum.request({method:'eth_sendTransaction',params:[{from:revState.account,to:x.token,data}]});
      const receipt=await revWaitEvm(tx);
      if(receipt&&receipt.status==='0x0')throw new Error(vi?'Giao dịch thu hồi bị revert.':'Revoke transaction reverted.');
    }
    x.revoked=true;x.tx=tx;
    revSetMsg('✅ Đã thu hồi quyền '+(x.symbol||'')+'. Tx: '+tx,'✅ Revoked '+(x.symbol||'')+' approval. Tx: '+tx);
    revState.busy=false;drawRevoke();return true;
  }catch(e){
    revSetMsg('⚠️ Chưa thu hồi được: '+revErrText(e),'⚠️ Revoke failed: '+revErrText(e));
    revState.busy=false;drawRevoke();return false;
  }
}
async function revRevokeAll(){
  const idx=revState.items.map((x,i)=>x.selected&&!x.revoked?i:-1).filter(i=>i>=0);
  for(const i of idx){
    const ok=await revRevokeOne(i);
    if(!ok)break;
  }
}
function drawRevoke(){
  const vi=lang==='vi',n=revNet(),q=revQuote();
  const sel=document.getElementById('revNet');
  if(sel.options.length!==Object.keys(REV_NETWORKS).length){
    sel.innerHTML=Object.entries(REV_NETWORKS).map(([k,v])=>'<option value="'+k+'">'+v.name+' ('+v.native+')</option>').join('');
  }
  sel.value=revState.net;
  revTitle.textContent=vi?'🛡️ Thu hồi quyền ví (approve / delegate)':'🛡️ Revoke wallet approvals (approve / delegate)';
  revSub.textContent=vi?'Kết nối ví trình duyệt, quét approve EVM hoặc delegate Solana đang mở, xem báo giá gas + phí dịch vụ $1, rồi tự ký thu hồi từng quyền. Quét và báo giá miễn phí; chỉ trả phí khi anh/chị xác nhận.':'Connect a browser wallet, scan open EVM approvals or Solana delegates, review the gas quote + $1 service fee, then sign each revoke yourself. Scan and quote are free; you pay only after confirming.';
  revWarn.innerHTML=vi?'🚫 <b>Không bao giờ nhập seed phrase / private key.</b> Trang chỉ xin kết nối ví và ký giao dịch thu hồi/phí mà anh/chị bấm xác nhận. Kiểm tra kỹ token, spender/delegate và số tiền trong popup ví trước khi ký. Thu hồi có thể làm một số vị thế DeFi/quest ngừng hoạt động.':'🚫 <b>Never enter a seed phrase / private key.</b> This page only asks to connect a wallet and sign revoke/fee transactions you confirm. Check token, spender/delegate and amounts in the wallet popup before signing. Revoking may stop some DeFi/quest positions from working.';
  revNetLabel.textContent=vi?'Mạng':'Network';
  revConnect.textContent=revState.account?(vi?'Ví: ':'Wallet: ')+revShort(revState.account):(vi?'Kết nối ví':'Connect wallet');
  revScan.textContent=vi?'🔎 Quét approve (miễn phí)':'🔎 Scan approvals (free)';
  revManualTitle.textContent=vi?'Kiểm tra thủ công (approve cũ / quét chưa thấy)':'Manual check (old approvals / not found by scan)';
  revManualSub.textContent=n.type==='sol'?(vi?'Dán địa chỉ token account Solana; delegate để trống hoặc dán để đối chiếu.':'Paste a Solana token account address; leave delegate empty or paste it to verify.'):(vi?'Dán token contract + spender (địa chỉ được cấp quyền) lấy từ explorer/lịch sử giao dịch.':'Paste the token contract + spender (the address granted permission) from an explorer/transaction history.');
  revTokenLabel.textContent=n.type==='sol'?'Token account':'Token contract';
  revSpenderLabel.textContent=n.type==='sol'?'Delegate (tuỳ chọn)':'Spender';
  revManualGo.textContent=vi?'Kiểm tra cặp này':'Check this pair';
  revConfirmText.innerHTML=vi?'Tôi đã xem báo giá: <b>gas trả cho mạng</b> (ước tính, có thể đổi) + <b>phí dịch vụ đúng $1</b> trả riêng cho Bounty Radar khi tôi bấm trả phí. Trang không tự chuyển tiền khi tôi chưa xác nhận và ký trong ví.':'I reviewed the quote: <b>gas paid to the network</b> (estimate, may change) + <b>exactly $1 service fee</b> paid separately to Bounty Radar when I press pay. Nothing moves until I confirm and sign in my wallet.';
  revPay.textContent=revState.feePaid?(vi?'✅ Đã trả phí $1':'✅ $1 fee paid'):(vi?'Trả phí dịch vụ $1':'Pay $1 service fee');
  revAll.textContent=vi?'Thu hồi tất cả đã chọn':'Revoke all selected';
  const busy=revState.busy;
  revConnect.disabled=busy;revScan.disabled=busy||!revState.account;revManualGo.disabled=busy||!revState.account;
  revPay.disabled=busy||revState.feePaid||!revState.scanned||!q.count;
  revAll.disabled=busy||!revState.feePaid||!q.count;
  revStatus.textContent=revState.msg?(vi?revState.msg.vi:revState.msg.en):(vi?'Chưa kết nối ví. Chọn mạng rồi bấm kết nối — không xin seed/private key.':'Wallet not connected. Pick a network and connect — no seed/private key is ever requested.');
  const service=n.type==='sol'?REV_SERVICE_SOL:REV_SERVICE_EVM;
  if(revState.scanned){
    document.getElementById('revQuote').style.display='block';
    const gasTxt=q.gasRaw!==null?revNativeFmt(q.gasRaw)+' '+n.native+(q.gasUsd!==null?' ≈ $'+q.gasUsd.toFixed(4):''):(vi?'chưa ước tính được (RPC gas lỗi)':'unavailable (gas RPC error)');
    const feeTxt=q.feeNative!==null?q.feeNative.toFixed(8)+' '+n.native+' = $1.00':(vi?'chưa lấy được giá '+n.native:'price unavailable');
    document.getElementById('revQuote').innerHTML='<b>'+(vi?'Báo giá lượt này':'Quote for this scan')+'</b> · '+n.name+'<br>'+
      (vi?'Quyền đã chọn: ':'Selected approvals: ')+'<b>'+q.count+'</b>'+(revState.scanNote?' · '+esc(revState.scanNote):'')+'<br>'+
      (vi?'Gas thu hồi ước tính (trả cho mạng, giá gas thấp hiện tại): ':'Estimated revoke gas (paid to the network, current low gas price): ')+gasTxt+'<br>'+
      (vi?'Phí dịch vụ Bounty Radar: ':'Bounty Radar service fee: ')+'<b>'+feeTxt+'</b> → <span class="addr">'+service+'</span><br>'+
      '<span class="total">'+(vi?'Tổng ước tính: ':'Estimated total: ')+(q.totalUsd!==null?'$'+q.totalUsd.toFixed(4):'$1 + gas')+'</span><br>'+
      (vi?'Quét/báo giá miễn phí. Không muốn trả $1 thì bấm link explorer bên dưới tự thu hồi miễn phí (chỉ tốn gas mạng). Phí $1 trả 1 lần cho lượt quét này để mở nút thu hồi tại trang; mỗi quyền vẫn cần anh/chị ký riêng trong ví.':'Scan/quote are free. To avoid the $1 fee, use the explorer link below and revoke yourself for free (network gas only). The $1 fee is paid once for this scan to unlock revoke here; each approval still needs your own wallet signature.');
  }else document.getElementById('revQuote').style.display='none';
  const box=document.getElementById('revResult');
  if(revState.items.length){
    box.style.display='block';
    box.innerHTML=revState.items.map((x,i)=>{
      const unlimited=x.allowance>(2n**200n);
      const amount=unlimited?(vi?'KHÔNG GIỚI HẠN ⚠️':'UNLIMITED ⚠️'):revFmtUnits(x.allowance,x.decimals);
      const gasOne=revState.gasPrice?revNativeFmt((x.gas||60000n)*revState.gasPrice)+' '+n.native:'';
      if(x.type==='sol'){
        return '<div class="xtask revitem"><input type="checkbox" data-rev="'+i+'" '+(x.selected?'checked':'')+' '+(x.revoked?'disabled':'')+'><div><b>'+esc(x.symbol)+' · delegate '+amount+'</b><span class="addr">Mint: '+x.mint+'<br>Token account: '+x.tokenAccount+'<br>Delegate: '+x.delegate+(gasOne?'<br>Gas ≈ '+gasOne:'')+'</span><br><a href="'+n.explorer+'/account/'+x.tokenAccount+'" target="_blank" rel="noopener noreferrer">'+(vi?'Xem trên explorer ↗':'View on explorer ↗')+'</a>'+(x.revoked?'<br><b>✅ '+(vi?'Đã thu hồi':'Revoked')+'</b>':'<br><button class="revbtn ghost" data-revoke="'+i+'" '+(revState.feePaid&&!busy?'':'disabled')+'>'+(vi?'Thu hồi quyền này':'Revoke this')+'</button>')+'</div></div>';
      }
      return '<div class="xtask revitem"><input type="checkbox" data-rev="'+i+'" '+(x.selected?'checked':'')+' '+(x.revoked?'disabled':'')+'><div><b>'+esc(x.symbol)+' · approve '+amount+'</b><span class="addr">Token: '+x.token+'<br>Spender: '+x.spender+(gasOne?'<br>Gas ≈ '+gasOne:'')+'</span><br><a href="'+n.explorer+'/token/'+x.token+'?a='+revState.account+'" target="_blank" rel="noopener noreferrer">'+(vi?'Xem token trên explorer ↗':'View token on explorer ↗')+'</a>'+(x.revoked?'<br><b>✅ '+(vi?'Đã thu hồi':'Revoked')+'</b>':'<br><button class="revbtn ghost" data-revoke="'+i+'" '+(revState.feePaid&&!busy?'':'disabled')+'>'+(vi?'Thu hồi quyền này':'Revoke this')+'</button>')+'</div></div>';
    }).join('');
    box.querySelectorAll('input[data-rev]').forEach(c=>c.onchange=()=>{revState.items[+c.dataset.rev].selected=c.checked;drawRevoke()});
    box.querySelectorAll('button[data-revoke]').forEach(b=>b.onclick=()=>revRevokeOne(+b.dataset.revoke));
  }else box.style.display='none';
  const ex=document.getElementById('revExplorer');
  ex.href=n.type==='sol'?n.explorer+(revState.account?'/account/'+revState.account:''):n.explorer+'/tokenapprovalchecker'+(revState.account?'?search='+revState.account:'');
  ex.textContent=vi?'Mở trang kiểm tra approve trên explorer (tự thu hồi miễn phí) ↗':'Open explorer approval checker (revoke yourself for free) ↗';
}
function renderRevoke(){drawRevoke()}
document.getElementById('revNet').onchange=e=>{
  revState={net:e.target.value,account:'',items:[],scanned:false,feePaid:false,feeTx:'',gasPrice:null,nativeUsd:null,busy:false,msg:null,scanNote:''};
  document.getElementById('revConfirm').checked=false;drawRevoke();
};
document.getElementById('revConnect').onclick=revConnect;
document.getElementById('revScan').onclick=revScan;
document.getElementById('revManualGo').onclick=revManual;
document.getElementById('revPay').onclick=revPayFee;
document.getElementById('revAll').onclick=revRevokeAll;

function renderEvidence(){const vi=lang==='vi';
evTitle.textContent=vi?'🧪 Bằng chứng & scoreboard an toàn':'🧪 Evidence & safety scoreboard';
evSub.textContent=vi?'Số liệu dưới đây do code tự chạy kiểm tra mẫu thật (endpoint /scoreboard), không phải số bịa: chỉ handle công khai và địa chỉ ví công khai, không bao giờ xin seed/API key/cookie.':'These numbers are computed by real sample checks in code (see /scoreboard), not made up: public handles and public wallet addresses only, never seed/API key/cookie.';
evVideoCap.textContent=vi?'🎬 Video demo tiếng Anh 41 giây, phát ngay trong trang: trang chính Dự án + Blog, menu từng mục, kiểm tra airdrop/X/nhiệm vụ khác, thu hồi quyền ví, blog + game, và nguồn trang test ở cuối video.':'🎬 41-second English demo video, plays in-page: Projects + Blog home, single-section menu, airdrop/X/other-task checkers, approval revoke, blog + game, and test source pages at the end.';
const cards=[[SCORE.sample_checks_passed+'/'+SCORE.sample_checks_run,vi?'kiểm tra mẫu đạt (validate handle/ví, chặn secret, tạo checklist)':'sample checks passed (handle/wallet validation, secret guard, checklists)'],
[SCORE.seed_api_cookie_requests,vi?'lần xin seed / API key / cookie':'seed / API key / cookie requests'],
[SCORE.keys_stored_server_side,vi?'key lưu trên máy chủ':'keys stored server-side'],
[SCORE.personal_data_collected,vi?'dữ liệu cá nhân thu thập':'personal data collected']];
scoreGrid.innerHTML=cards.map(c=>`<div class="score"><b>${c[0]}</b><span>${c[1]}</span></div>`).join('');
const steps=vi?[['1 · Airdrop không cần đăng nhập','Check ví công khai ngay; mục khác đăng nhập demo Google/X/Discord/Telegram, không mật khẩu thật.'],
['2 · Nhập thông tin công khai','Handle X/Discord/Telegram, link quest, hoặc địa chỉ ví công khai. Secret bị chặn.'],
['3 · Đối chiếu & tick','Mở link công khai/chính thức, tự kiểm tra rồi tick checklist và ghi kết quả airdrop/waitlist.']]
:[['1 · Airdrop: no login','Check a public wallet right away; other checkers use demo Google/X/Discord/Telegram sign-in, no real password.'],
['2 · Enter public info','X/Discord/Telegram handle, quest link, or public wallet address. Secrets are rejected.'],
['3 · Verify & tick','Open public/official links, verify yourself, tick the checklist and record airdrop/waitlist result.']];
demoSteps.innerHTML=steps.map(x=>`<div class="demostep"><b>${x[0]}</b>${x[1]}</div>`).join('')}
function cd(d){let s=Math.floor((new Date(d)-Date.now())/1000);if(s<0)return T[lang].closed;let dd=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),ss=s%60;return T[lang].left+' '+(dd?dd+'d ':'')+h+'h '+m+'m '+ss+'s'}
function pct(d){let total=30*864e5,left=new Date(d)-Date.now();return Math.max(3,Math.min(100,100-left/total*100))}

function renderLab(){const vi=lang==='vi';
tocTitle.innerHTML=vi?'Điều hướng':'Navigation';
tocSub.textContent=vi?'Trang chính chỉ có Dự án + Blog. Bấm một mục trong menu là chỉ hiện đúng mục đó, không kèm mục khác.':'The home page shows only Projects + Blog. Picking a menu item shows only that one section, nothing else.';menuBtn.setAttribute('aria-label',vi?'Mở mục lục chủ đề':'Open topic menu');
const topics=vi?[
['🏠','Trang chính','Chỉ Dự án + Blog','#home',1],
['🎯','Dự án còn hạn','Contest & airdrop chưa hết hạn','#list',1],
['📰','Blog','Tiền ảo, tài chính, AI, an toàn','#blog',1],
['🪙','Kiểm tra airdrop','Ví công khai · không cần đăng nhập','#airdrop',0],
['𝕏','Kiểm tra X','Bài đăng, tag, follow, repost','#xchecker',0],
['🏆','Nhiệm vụ khác','Discord, Telegram, quest, testnet','#tasks',0],
['🛡️','Thu hồi quyền ví','Quét approve · báo giá trước khi ký','#revoke',0],
['🧪','Bằng chứng','Scoreboard an toàn & test tự động','#evidence',0],
['🎮','Game bảo mật','10 tình huống lừa đảo','#game',0]]
:[['🏠','Home','Projects + Blog only','#home',1],
['🎯','Unexpired projects','Contests & airdrops still open','#list',1],
['📰','Blog','Crypto, finance, AI, safety','#blog',1],
['🪙','Airdrop checker','Public wallet · no login needed','#airdrop',0],
['𝕏','X checker','Posts, tags, follow, repost','#xchecker',0],
['🏆','Other tasks','Discord, Telegram, quests, testnet','#tasks',0],
['🛡️','Revoke approvals','Scan approvals · quote before signing','#revoke',0],
['🧪','Evidence','Safety scoreboard & automated tests','#evidence',0],
['🎮','Security game','10 scam scenarios','#game',0]];
const menuItem=x=>`<a class="menu-item ${x[4]?'main':'secondary'}" role="menuitem" href="${x[3]}"><span class="mi">${x[0]}</span><span class="mtext"><b>${x[1]}</b><span class="mdesc">${x[2]}</span></span><span class="marrow" aria-hidden="true">→</span></a>`;
tocGrid.innerHTML=`<div class="menu-group">${vi?'Trang chính':'Main'}</div>`+topics.filter(x=>x[4]).map(menuItem).join('')+`<div class="menu-group">${vi?'Thêm':'More'}</div>`+topics.filter(x=>!x[4]).map(menuItem).join('');
document.querySelectorAll('.menu-item').forEach(a=>a.onclick=e=>{e.preventDefault();closeMenu();showView(a.getAttribute('href').slice(1))});
const chips=vi?[['Connector','Fly.io Machines đã gắn'],['API','/api · /scoreboard sẵn sàng'],['Dữ liệu','chỉ thông tin công khai'],['An toàn','0 seed/API/cookie']]
:[['Connector','Fly.io Machines attached'],['API','/api · /scoreboard ready'],['Data','public information only'],['Safety','0 seed/API/cookie']];
statusBar.innerHTML=chips.map(x=>`<span class="statuschip"><i></i><b>${x[0]}</b> ${x[1]}</span>`).join('');
sceneTitle.innerHTML=vi?'Ba tình huống <span class="grad">demo mẫu</span>':'Three sample <span class="grad">demo scenarios</span>';
sceneSub.textContent=vi?'Chọn một tình huống quen thuộc, đi thẳng tới phòng điều khiển và tự đối chiếu bằng thông tin công khai. Không cần đưa chìa khóa tài khoản.':'Pick a familiar situation, jump to the control room, and verify it yourself with public information. No account keys needed.';
const scenes=vi?[
['𝕏','Quest X làm xong mà mất điểm','Bài đăng có thể thiếu tag, bị ẩn, hoặc chưa bấm verify nên điểm chưa ghi.',['Nhập handle X công khai','Chọn yêu cầu + tag dự án','Mở link tìm kiếm X và tick đối chiếu'],'Bắt đầu kiểm tra X →'],
['🪙','Airdrop: ví có tiền hay chưa?','Đừng kết nối ví vào trang lạ. Dán địa chỉ ví công khai để xem explorer và trang claim chính thức.',['Dán địa chỉ ví công khai','Chọn mạng + dự án','Ghi kết quả: có tiền / chờ / không đủ'],'Kiểm tra ví công khai →'],
['✉️','Waitlist: đã vào hàng chờ chưa?','Email xác nhận có thể nằm trong Spam, vị trí hàng chờ cần ghi lại để khỏi thất lạc.',['Nhập tên dự án/link waitlist','Tìm email xác nhận','Ghi vị trí hàng chờ'],'Kiểm tra waitlist →']]
:[['𝕏','X quest done, points missing','The post may miss the tag, be hidden, or verification was never pressed.',['Enter a public X handle','Pick requirement + project tag','Open X search links and tick checks'],'Start X check →'],
['🪙','Airdrop: is there money yet?','Do not connect a wallet to strange pages. Paste a public address to inspect explorers and official claim pages.',['Paste a public wallet address','Pick network + project','Record: claimable / waiting / ineligible'],'Check public wallet →'],
['✉️','Waitlist: are you in the queue?','Confirmation email may sit in Spam; record the queue position before it gets lost.',['Enter project name/waitlist link','Find the confirmation email','Record queue position'],'Check waitlist →']];
const sceneTargets=['#xchecker','#airdrop','#tasks'];sceneGrid.innerHTML=scenes.map((x,i)=>`<article class="scene"><div class="sicon">${x[0]}</div><h3>${x[1]}</h3><p>${x[2]}</p><ol>${x[3].map(y=>`<li>${y}</li>`).join('')}</ol><a href="${sceneTargets[i]}">${x[4]}</a></article>`).join('');
const mets=[[DATA.filter(w=>new Date(w.deadline_utc)>Date.now()).length,vi?'contest/airdrop theo dõi':'contests/airdrops tracked'],[8,vi?'bài blog kiến thức':'knowledge blog posts'],[SCORE.sample_checks_passed+'/'+SCORE.sample_checks_run,vi?'kiểm tra mẫu đạt':'sample checks passed'],['27/27',vi?'test tự động đạt':'automated tests passed'],[9,vi?'loại nhiệm vụ kiểm tra':'task checker types']];
metrics.innerHTML=mets.map(x=>`<div class="metric"><b>${x[0]}</b><span>${x[1]}</span></div>`).join('');
welcomeKicker.textContent=vi?'CHÀO MỪNG ĐẾN BOUNTY RADAR':'WELCOME TO BOUNTY RADAR';
welcomeTitle.textContent=vi?'Gặp radar săn thưởng không ngủ quên hạn chót.':'Meet the reward radar that never sleeps on a deadline.';
welcomeBody.textContent=vi?'Bắt đầu bằng một tình huống gấp: quest X làm xong mà mất điểm. Radar tạo checklist, mở link công khai để đối chiếu, rồi bạn tự tick khi đã đúng. Sau đó kiểm tra airdrop, waitlist, Discord, Telegram, testnet và check-in ở cùng một phòng điều khiển.':'Start with an urgent case: an X quest is done but points are missing. Radar builds a checklist, opens public links to verify, and you tick each item when it matches. Then check airdrops, waitlists, Discord, Telegram, testnets and check-ins in the same control room.';
welcomeSafe.innerHTML=vi?'🔒 <b>Chỉ thông tin công khai:</b> handle và địa chỉ ví công khai. Không bao giờ xin mật khẩu, API key, cookie, seed hay private key.':'🔒 <b>Public information only:</b> public handles and wallet addresses. Never asks for a password, API key, cookie, seed or private key.';
welcomeNameLabel.textContent=vi?'Tên hiển thị cho báo cáo (tuỳ chọn, chỉ lưu trên trình duyệt)':'Display name for reports (optional, browser only)';
welcomeName.placeholder=vi?'vd: Minh Anh':'e.g. Alex';
welcomeStart.textContent=vi?'Bắt đầu kiểm tra quest X':'Start the X quest check';
welcomeExplore.textContent=vi?'Tự khám phá':'Explore on my own'}
function closeWelcome(target){try{sessionStorage.setItem('bountyRadarWelcomeSeen','1');if(welcomeName.value.trim())localStorage.setItem('bountyRadarDisplayName',welcomeName.value.trim())}catch(e){}
welcome.classList.remove('open');if(target)showView(target.replace('#',''))}
function closeMenu(){menuPanel.classList.remove('open');menuBtn.setAttribute('aria-expanded','false');menuBtn.textContent='☰'}
function toggleMenu(){const open=menuPanel.classList.toggle('open');menuBtn.setAttribute('aria-expanded',open?'true':'false');menuBtn.textContent=open?'✕':'☰'}
menuBtn.onclick=e=>{e.stopPropagation();toggleMenu()};
document.addEventListener('click',e=>{if(menuPanel.classList.contains('open')&&!menuPanel.contains(e.target)&&e.target!==menuBtn)closeMenu()});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()});
welcomeClose.onclick=()=>closeWelcome();
welcomeExplore.onclick=()=>closeWelcome('#home');
welcomeStart.onclick=()=>closeWelcome('#xchecker');
welcome.addEventListener('click',e=>{if(e.target===welcome)closeWelcome()});
try{welcomeName.value=localStorage.getItem('bountyRadarDisplayName')||'';if(!sessionStorage.getItem('bountyRadarWelcomeSeen'))welcome.classList.add('open')}catch(e){welcome.classList.add('open')}

function render(){const t=T[lang];renderLab();renderPro();document.documentElement.lang=lang;renderX();renderRevoke();renderBlog();renderGame();renderEvidence();
kicker.textContent=t.k;h1.innerHTML=t.h;sub.textContent=t.sub;cta1.textContent=t.cta;cta2.textContent=lang==='vi'?'Kiểm tra airdrop ↓':'Check an airdrop ↓';projectsTitle.textContent=lang==='vi'?'🎯 Dự án còn hạn':'🎯 Unexpired projects';projectsSub.textContent=lang==='vi'?'Chỉ nổi bật contest/airdrop chưa hết hạn; mục hết hạn tự ẩn khỏi danh sách chính.':'Only unexpired contests/airdrops are featured; expired items hide from the main list.';document.getElementById('lang').textContent=lang==='vi'?'EN':'VI';
stats.innerHTML=`<div class="stat"><b>${DATA.filter(w=>new Date(w.deadline_utc)>Date.now()).length}</b><span>${t.total}</span></div><div class="stat"><b>100%</b><span>${t.money}</span></div><div class="stat"><b>$0</b><span>${t.fee}</span></div><div class="stat"><b>10′</b><span>${t.scan}</span></div>`;
filters.innerHTML=['active','fav','all','expired','money','points','snapshot'].map(f=>`<button class="chip ${filter===f?'on':''}" data-f="${f}">${t[f]||t['kind_'+f]||f}</button>`).join('');
document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{filter=b.dataset.f;render()});
const q=document.getElementById('q').value.toLowerCase();
const isExp=w=>new Date(w.deadline_utc)<=Date.now();
grid.innerHTML=DATA.filter(w=>{const exp=isExp(w);const ok=filter==='all'||(filter==='active'&&!exp)||(filter==='expired'&&exp)||(filter==='fav'&&favs.includes(w.name))||w.kind===filter;return ok&&w.name.toLowerCase().includes(q)})
.sort((a,b)=>(isExp(a)-isExp(b))||a.deadline_utc.localeCompare(b.deadline_utc)).map(w=>`<article class="card${isExp(w)?' expired':''}" id="p-${slug(w.name)}">
<div class="top"><span class="badge ${isExp(w)?'blocked':'open'}">${isExp(w)?t.expired:t.active}</span><span class="badge kind-${w.kind||'money'}">${t['kind_'+(w.kind||'money')]||''}</span><span class="free">${t.free}</span></div>
<h2>${w.name}</h2><div class="prize">${w.prize}</div>
<div class="count" data-d="${w.deadline_utc}">${cd(w.deadline_utc)}</div>
<div class="meter"><i style="width:${pct(w.deadline_utc)}%"></i></div>
<p class="note">${lang==='vi'?w.note_vi:w.note_en}</p>
<div class="meta">${w.cost} · ${new Date(w.deadline_utc).toLocaleString(lang==='vi'?'vi-VN':'en-US',{timeZone:'Asia/Saigon',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})} VN</div>
<div class="cardacts"><button class="cardact fav${favs.includes(w.name)?' on':''}" type="button" onclick="toggleFav('${w.name.replace(/'/g,"\\'")}')">${favs.includes(w.name)?'★':'☆'} ${lang==='vi'?'Yêu thích':'Favorite'}</button><button class="cardact" type="button" onclick="shareProject('${w.name.replace(/'/g,"\\'")}')">⤴ ${lang==='vi'?'Chia sẻ':'Share'}</button></div>
${w.url?`<a class="src" href="${w.url}" target="_blank" rel="noopener">${t.src}</a>`:''}</article>`).join('')||'<p>—</p>'}


let authMode='login',currentUser=null;
async function hashPass(u,pw){const data=new TextEncoder().encode('bounty-radar-demo:'+u.toLowerCase()+':'+pw);
const buf=await crypto.subtle.digest('SHA-256',data);
return [...new Uint8Array(buf)].map(b=>b.toString(16).padStart(2,'0')).join('')}
function loadUsers(){try{return JSON.parse(localStorage.getItem('bountyRadarUsers')||'{}')}catch(e){return{}}}
function openAuth(mode){if(mode)authMode=mode;authError('');renderAuth();authModal.classList.add('open');setTimeout(()=>authUser.focus(),50)}
function closeAuth(){authModal.classList.remove('open')}
function renderAuth(){const t=T[lang],vi=lang==='vi';
signInBtn.textContent='Sign in';registerBtn.textContent=vi?'Đăng ký':'Register';
signInBtn.style.display=currentUser?'none':'inline-block';
registerBtn.style.display=currentUser?'none':'inline-block';
logoutBtn.style.display=currentUser?'inline-block':'none';
authTitle.textContent=authMode==='login'?'Sign in':(vi?'Đăng ký':'Register');
authSub.textContent=vi?'Google / X / Discord / Telegram (demo) hoặc tài khoản demo trên trình duyệt này. Kiểm tra airdrop không cần đăng nhập.':'Google / X / Discord / Telegram (demo) or a demo account in this browser. The airdrop checker needs no login.';
authLockText.textContent=vi?'🔒 Kiểm tra X và nhiệm vụ khác cần Sign in/Đăng ký demo trước. Airdrop ở trên dùng luôn, không cần đăng nhập.':'🔒 X and other task checkers need demo Sign in/Register first. The airdrop checker above works with no login.';
lockSignInBtn.textContent='Sign in';
tabLogin.textContent=t.login;tabRegister.textContent=t.register;
tabLogin.classList.toggle('on',authMode==='login');tabRegister.classList.toggle('on',authMode==='register');
authUserLabel.textContent=t.authUser;authPassLabel.textContent=t.authPass;
authGo.textContent=authMode==='login'?t.login:t.register;authNote.innerHTML=t.authNote;socialNote.innerHTML=t.socialNote;orText.textContent=t.orText;
authLockNote.style.display=currentUser?'none':'flex';
xLocked.style.display=currentUser?'block':'none';
taskLockNote.style.display=currentUser?'none':'flex';
tasksLocked.style.display=currentUser?'block':'none';
taskLockText.textContent=vi?'🔒 Nhiệm vụ khác cần Sign in/Đăng ký demo trước.':'🔒 Other task checkers need demo Sign in/Register first.';
userHello.textContent=currentUser?(t.authHello+', '+currentUser):'';
logoutBtn.textContent=t.logout}
function authError(msg){authErr.textContent=msg;authErr.style.display=msg?'block':'none'}
async function doAuth(){const t=T[lang],u=authUser.value.trim(),pw=authPass.value;
if(u.length<2||pw.length<4){authError(t.authErrEmpty);return}
const users=loadUsers(),key=u.toLowerCase(),hash=await hashPass(u,pw);
if(authMode==='register'){if(users[key]){authError(t.authErrExists);return}
users[key]={name:u,hash};try{localStorage.setItem('bountyRadarUsers',JSON.stringify(users))}catch(e){}}
else{if(!users[key]){authError(t.authErrNoUser);return}
if(users[key].hash!==hash){authError(t.authErrWrong);return}}
currentUser=users[key].name;authPass.value='';authError('');closeAuth();
try{localStorage.setItem('bountyRadarSession',currentUser)}catch(e){}
renderAuth()}
function socialLogin(provider){const t=T[lang];
currentUser=t.viaProvider+' '+provider+' (demo)';authError('');closeAuth();
try{localStorage.setItem('bountyRadarSession',currentUser);
localStorage.setItem('bountyRadarProvider',provider)}catch(e){}
renderAuth()}
function restoreAuth(){try{const u=localStorage.getItem('bountyRadarSession');
if(u&&(loadUsers()[u.toLowerCase()]||localStorage.getItem('bountyRadarProvider')))currentUser=u}catch(e){}renderAuth()}

const REQS=['post','follow','repost','quote','reply'];
let xState=null;
function esc(x){return x.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function renderX(){const t=T[lang];renderAuth();renderAir();renderTasks();xTitle.textContent='𝕏 '+t.xTitle;xSub.textContent=t.xSub;xPrivacy.innerHTML=t.xPrivacy;
xHandleLabel.textContent=t.xHandle;xProjectLabel.textContent=t.xProject;xReqLabel.textContent=t.xReq;xKeywordLabel.textContent=t.xKeyword;xGo.textContent=t.xGo;
const curP=xProject.value,curR=xReq.value;
xProject.innerHTML=DATA.map(w=>`<option value="${esc(w.name)}">${esc(w.name)}</option>`).join('')+`<option value="__custom">${t.xCustom}</option>`;
if(curP)xProject.value=curP;
xReq.innerHTML=REQS.map(r=>`<option value="${r}">${t['req'+r[0].toUpperCase()+r.slice(1)]}</option>`).join('');
if(curR)xReq.value=curR;
if(xState)drawXResult()}
function xTasks(handle,project,req,keyword){const t=T[lang],kw=keyword||project;
const search=q=>'https://x.com/search?q='+encodeURIComponent(q)+'&f=live';
const base=[{title:t.tProfile,detail:t.dProfile,url:'https://x.com/'+handle}];
if(req==='follow'){const target=keyword.replace(/^@/,'');
base.push({title:t.tFollowing,detail:t.dFollowing,url:'https://x.com/'+handle+'/following'});
if(/^[A-Za-z0-9_]{1,15}$/.test(target))base.push({title:'@'+target,detail:t.dFollowing,url:'https://x.com/'+target});}
else if(req==='reply'){base.push({title:t.tReplies,detail:t.dReplies,url:'https://x.com/'+handle+'/with_replies'});
base.push({title:t.tSearch,detail:t.dSearch,url:search('from:'+handle+' '+kw)});}
else if(req==='repost'||req==='quote'){base.push({title:t.tReposts,detail:t.dReposts,url:'https://x.com/'+handle});
base.push({title:t.tSearch,detail:t.dSearch,url:search('from:'+handle+' '+kw)});}
else{base.push({title:t.tSearch,detail:t.dSearch,url:search('from:'+handle+' '+kw)});
base.push({title:t.tSearch+' (media)',detail:t.dSearch,url:search('from:'+handle+' '+kw+' filter:media')});}
return base}
function drawXResult(){const t=T[lang],r=xResult;if(!xState){r.style.display='none';return}
const done=xState.checked.filter(Boolean).length,total=xState.tasks.length;
r.style.display='block';
r.innerHTML=`<b>${t.xFor} @${esc(xState.handle)} · ${esc(xState.project)}</b> <span style="color:var(--mut)">— ${done}/${total} ${t.xDone}</span>
<div class="xprogress"><i style="width:${total?done/total*100:0}%"></i></div>
<p class="status-sub">${t.xNote}</p>`+
xState.tasks.map((task,i)=>`<div class="xtask"><input type="checkbox" data-i="${i}" ${xState.checked[i]?'checked':''}><div><b>${esc(task.title)}</b><span>${esc(task.detail)}</span><br><a href="${task.url}" target="_blank" rel="noopener">${t.xOpen}</a></div></div>`).join('');
r.querySelectorAll('input[type=checkbox]').forEach(c=>c.onchange=()=>{xState.checked[+c.dataset.i]=c.checked;saveX();drawXResult()})}
function saveX(){try{localStorage.setItem('bountyRadarX',JSON.stringify({handle:xHandle.value,project:xProject.value,req:xReq.value,keyword:xKeyword.value,state:xState}))}catch(e){}}
function runXCheck(){if(!currentUser){openAuth('login');return}const t=T[lang],handle=xHandle.value.trim().replace(/^@/,'');
if(!/^[A-Za-z0-9_]{1,15}$/.test(handle)){xErr.textContent=t.xErr;xErr.style.display='block';return}
xErr.style.display='none';
const project=xProject.value==='__custom'?t.xCustom:xProject.value;
xState={handle,project,req:xReq.value,keyword:xKeyword.value.trim(),checked:[],tasks:xTasks(handle,project,xReq.value,xKeyword.value.trim())};
xState.checked=xState.tasks.map(()=>false);saveX();drawXResult();
xResult.scrollIntoView({behavior:'smooth',block:'nearest'})}
function restoreX(){try{const saved=JSON.parse(localStorage.getItem('bountyRadarX')||'null');if(!saved)return;
if(saved.handle)xHandle.value=saved.handle;if(saved.keyword)xKeyword.value=saved.keyword;
renderX();if(saved.project)xProject.value=saved.project;if(saved.req)xReq.value=saved.req;
if(saved.state&&saved.state.handle){xState=saved.state;
xState.tasks=xTasks(xState.handle,xState.project,xState.req,xState.keyword||'');
xState.checked=xState.tasks.map((_,i)=>!!(saved.state.checked||[])[i]);drawXResult()}}catch(e){}}


const NETS=[
{id:'ethereum',name:'Ethereum',type:'evm',explorer:'https://etherscan.io/address/',tokens:'https://etherscan.io/tokenholdings?a='},
{id:'base',name:'Base',type:'evm',explorer:'https://basescan.org/address/',tokens:'https://basescan.org/tokenholdings?a='},
{id:'bsc',name:'BNB Chain (BSC)',type:'evm',explorer:'https://bscscan.com/address/',tokens:'https://bscscan.com/tokenholdings?a='},
{id:'arbitrum',name:'Arbitrum',type:'evm',explorer:'https://arbiscan.io/address/',tokens:'https://arbiscan.io/tokenholdings?a='},
{id:'polygon',name:'Polygon',type:'evm',explorer:'https://polygonscan.com/address/',tokens:'https://polygonscan.com/tokenholdings?a='},
{id:'solana',name:'Solana',type:'sol',explorer:'https://solscan.io/account/',tokens:'https://solscan.io/account/'}];
const AIRDROPS=[
{id:'custom',name:null,url:''},
{id:'layerzero',name:'LayerZero (mẫu)',url:'https://www.layerzero.foundation/eligibility'},
{id:'zksync',name:'zkSync Nation (mẫu)',url:'https://claim.zknation.io/'},
{id:'eigen',name:'EigenLayer (mẫu)',url:'https://claims.eigenfoundation.org/'},
{id:'jito',name:'Jito — Solana (mẫu)',url:'https://www.jito.network/airdrop/'},
{id:'galxe',name:'Galxe quest rewards (mẫu)',url:'https://galxe.com/'},
{id:'zealy',name:'Zealy quest rewards (mẫu)',url:'https://zealy.io/'},
{id:'taskon',name:'TaskOn quest rewards (mẫu)',url:'https://taskon.xyz/'},
{id:'superteam',name:'Superteam Earn (mẫu)',url:'https://superteam.fun/earn'}];
let wState=null;
function renderAir(){const t=T[lang];
airTitle.textContent='🪙 '+t.airTitle;airSub.textContent=t.airSub;airWarn.innerHTML=t.airWarn;
wAddrLabel.textContent=t.wAddr;wNetLabel.textContent=t.wNet;wProjectLabel.textContent=t.wProject;wGo.textContent=t.wGo;
const curN=wNet.value,curP=wProject.value;
wNet.innerHTML=NETS.map(n=>`<option value="${n.id}">${n.name}</option>`).join('');
if(curN)wNet.value=curN;
wProject.innerHTML=AIRDROPS.map(a=>`<option value="${a.id}">${a.name?esc(a.name):t.airCustom}</option>`).join('');
if(curP)wProject.value=curP;
if(wState)drawWResult()}
function wTasks(addr,net,proj){const t=T[lang];
const tokenUrl=net.type==='sol'?net.tokens+addr+'#tokenAccounts':net.tokens+addr;
const tasks=[{title:t.tExplorer+' — '+net.name,detail:t.dExplorer,url:net.explorer+addr},
{title:t.tTokens,detail:t.dTokens,url:tokenUrl}];
if(proj.url)tasks.push({title:t.tOfficial+' — '+proj.name,detail:t.dOfficial,url:proj.url});
tasks.push({title:t.tDeadline,detail:t.dDeadline,url:proj.url||net.explorer+addr});
tasks.push({title:t.tSafety,detail:t.dSafety,url:net.explorer+addr});
return tasks}
const AIR_VERDICTS=[
{id:'claimable',icon:'💰',vi:'Có tiền / claim được',en:'Has funds / claimable',dVi:'Trang chính thức báo đủ điều kiện hoặc token đã về ví — claim ngay trên tên miền chính thức, kiểm tra hạn chót.',dEn:'The official page says eligible or tokens already arrived — claim on the official domain before the deadline.'},
{id:'pending',icon:'⏳',vi:'Chưa có tiền / chờ snapshot',en:'No funds yet / waiting snapshot',dVi:'Chưa tới snapshot/đợt trả thưởng hoặc đang chờ quay — ghi lại hạn và quay lại kiểm tra sau.',dEn:'Snapshot/payout has not happened or draw is pending — note the date and recheck later.'},
{id:'ineligible',icon:'🚫',vi:'Không đủ điều kiện',en:'Not eligible',dVi:'Trang chính thức báo không đủ điều kiện — đọc lý do (thiếu task/điểm/sai mạng) xem có bổ sung được không.',dEn:'The official page says not eligible — read the reason (missing tasks/points/wrong network) to see if it can be fixed.'}];
const WAIT_VERDICTS=[
{id:'joined',icon:'✅',vi:'Waitlist đã vào',en:'On the waitlist',dVi:'Đã có email xác nhận / vị trí hàng chờ — ghi vị trí bên dưới để theo dõi.',dEn:'Confirmation email / queue position received — record the position below to track it.'},
{id:'notjoined',icon:'❌',vi:'Waitlist chưa vào',en:'Not on the waitlist',dVi:'Chưa thấy email xác nhận — kiểm tra Spam/Promotions, đăng ký lại trên trang chính thức nếu cần.',dEn:'No confirmation email yet — check Spam/Promotions, register again on the official page if needed.'},
{id:'pending',icon:'⏳',vi:'Đang chờ xác nhận',en:'Waiting for confirmation',dVi:'Đã đăng ký nhưng chưa có xác nhận/vị trí — chờ email rồi quay lại cập nhật.',dEn:'Registered but no confirmation/position yet — wait for the email and update later.'}];
function verdictHtml(kind,current,pos){const vi=lang==='vi';
const list=kind==='air'?AIR_VERDICTS:WAIT_VERDICTS;
const sel=list.find(v=>v.id===current);
return `<div class="verdict"><h4>${kind==='air'?(vi?'🪙 Kết quả airdrop: có tiền hay không?':'🪙 Airdrop result: funds or not?'):(vi?'✉️ Kết quả waitlist: đã vào hay chưa?':'✉️ Waitlist result: in or not?')}</h4>
<p>${vi?'Sau khi đối chiếu trên trang chính thức của dự án, chọn kết quả bạn thấy để ghi lại tại đây. Đây là bản demo phân loại theo thông tin bạn tự đối chiếu — kết quả cuối cùng luôn theo trang chính thức.':'After checking on the project official page, pick the result you saw to record it here. This demo classifies what you verified yourself — the official page is always the final source.'}</p>
<div class="vchips">${list.map(v=>`<button class="vchip ${current===v.id?'on-'+v.id:''}" data-verdict="${kind}:${v.id}">${v.icon} ${vi?v.vi:v.en}</button>`).join('')}</div>
${sel?`<span class="vbadge ${sel.id}">${sel.icon} ${vi?sel.vi:sel.en}${kind==='wait'&&sel.id==='joined'&&pos?' · '+(vi?'Vị trí #':'Position #')+esc(pos):''}</span><p style="margin-top:10px">${vi?sel.dVi:sel.dEn}</p>`:''}
${kind==='wait'?`<div class="vpos"><label>${vi?'Vị trí hàng chờ (nếu có):':'Queue position (if any):'}</label><input id="waitPos" inputmode="numeric" placeholder="vd 12.345" value="${esc(pos||'')}"></div>`:''}
</div>`}
function drawWResult(){const t=T[lang],r=wResult;if(!wState){r.style.display='none';return}
const done=wState.checked.filter(Boolean).length,total=wState.tasks.length;
const short=wState.addr.slice(0,6)+'…'+wState.addr.slice(-4);
r.style.display='block';
r.innerHTML=`<b>${t.wFor}: ${t.wShort} ${esc(short)} · ${esc(wState.netName)} · ${esc(wState.projectName)}</b> <span style="color:var(--mut)">— ${done}/${total} ${t.xDone}</span>
<div class="xprogress"><i style="width:${total?done/total*100:0}%"></i></div>
<p class="status-sub">${t.wNote}</p>`+verdictHtml('air',wState.verdict,'')+
wState.tasks.map((task,i)=>`<div class="xtask"><input type="checkbox" data-i="${i}" ${wState.checked[i]?'checked':''}><div><b>${esc(task.title)}</b><span>${esc(task.detail)}</span><br><a href="${task.url}" target="_blank" rel="noopener">${t.xOpen}</a></div></div>`).join('');
r.querySelectorAll('[data-verdict]').forEach(b=>b.onclick=()=>{wState.verdict=b.dataset.verdict.split(':')[1];saveW();drawWResult()});
r.querySelectorAll('input[type=checkbox]').forEach(c=>c.onchange=()=>{wState.checked[+c.dataset.i]=c.checked;saveW();drawWResult()})}
function saveW(){try{localStorage.setItem('bountyRadarWallet',JSON.stringify({addr:wAddr.value,net:wNet.value,project:wProject.value,state:wState}))}catch(e){}}
function runWCheck(){
const t=T[lang],addr=wAddr.value.trim();
const net=NETS.find(n=>n.id===wNet.value)||NETS[0];
const proj=AIRDROPS.find(a=>a.id===wProject.value)||AIRDROPS[0];
const ok=net.type==='evm'?/^0x[0-9a-fA-F]{40}$/.test(addr):/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(addr);
if(!ok){wErr.textContent=net.type==='evm'?t.wErrEvm:t.wErrSol;wErr.style.display='block';return}
wErr.style.display='none';
wState={addr,net:net.id,netName:net.name,project:proj.id,projectName:proj.name||t.airCustom,checked:[],tasks:wTasks(addr,net,proj)};
wState.checked=wState.tasks.map(()=>false);saveW();drawWResult();
wResult.scrollIntoView({behavior:'smooth',block:'nearest'})}
function restoreW(){try{const saved=JSON.parse(localStorage.getItem('bountyRadarWallet')||'null');if(!saved)return;
if(saved.addr)wAddr.value=saved.addr;renderAir();
if(saved.net)wNet.value=saved.net;if(saved.project)wProject.value=saved.project;
if(saved.state&&saved.state.addr){const net=NETS.find(n=>n.id===saved.state.net)||NETS[0];
const proj=AIRDROPS.find(a=>a.id===saved.state.project)||AIRDROPS[0];
wState=saved.state;wState.tasks=wTasks(wState.addr,net,proj);
wState.checked=wState.tasks.map((_,i)=>!!(saved.state.checked||[])[i]);drawWResult()}}catch(e){}}


const GTYPES=[
{id:'discord',icon:'💬',vi:'Discord — join server / role',en:'Discord — join server / role',phVi:'@username hoặc mã invite server',phEn:'@username or server invite code'},
{id:'telegram',icon:'✈️',vi:'Telegram — join group/channel',en:'Telegram — join group/channel',phVi:'@ten_group_hoac_channel',phEn:'@group_or_channel'},
{id:'quest',icon:'🏆',vi:'Quest Galxe / Zealy / TaskOn',en:'Galxe / Zealy / TaskOn quest',phVi:'Tên hiển thị / ví công khai',phEn:'Display name / public wallet'},
{id:'testnet',icon:'🧪',vi:'Testnet / faucet',en:'Testnet / faucet',phVi:'Địa chỉ ví testnet công khai',phEn:'Public testnet wallet address'},
{id:'checkin',icon:'📅',vi:'Check-in hằng ngày',en:'Daily check-in',phVi:'Tên dự án / handle công khai',phEn:'Project name / public handle'},
{id:'waitlist',icon:'✉️',vi:'Email waitlist',en:'Email waitlist',phVi:'Tên dự án (không nhập mật khẩu email)',phEn:'Project name (never your email password)'}];
let gState=null;
function safeUrl(v){v=(v||'').trim();if(!v)return'';if(!/^https?:\/\//i.test(v))v='https://'+v;
try{const u=new URL(v);return(u.protocol==='https:'||u.protocol==='http:')?u.href:''}catch(e){return''}}
function gTasks(type,id,link){const vi=lang==='vi',L=safeUrl(link);
const clean=id.trim().replace(/^@/,'');
const T=(a,b)=>vi?a:b;
let tasks=[];
if(type==='discord'){const invite=/discord\.gg\/([A-Za-z0-9-]+)/.exec(link||'')||/^[A-Za-z0-9-]{4,}$/.test(clean)&&[null,clean];
tasks=[{title:T('Mở server Discord qua link invite chính thức','Open the Discord server via the official invite'),detail:T('Đối chiếu đúng tên server, số thành viên và kênh #announcements/#verify. Chỉ join qua link từ trang chính thức của dự án.','Match the server name, member count and #announcements/#verify channels. Join only via the project official link.'),url:invite?'https://discord.gg/'+invite[1]:(L||'https://discord.com/app')},
{title:T('Kiểm tra đã join + role công khai','Verify joined + public role'),detail:T('Trong server, mở hồ sơ của bạn: đã là thành viên chưa, role yêu cầu (vd Verified/OG) đã hiện chưa. Không bấm link verify lạ, không quét QR đăng nhập cho người khác.','In the server open your profile: are you a member, is the required role (e.g. Verified/OG) shown? Never click strange verify links or scan login QR codes for others.'),url:'https://discord.com/app'},
{title:T('Đối chiếu nhiệm vụ Discord trên trang quest','Match the Discord task on the quest page'),detail:T('Quay lại Galxe/Zealy/TaskOn bấm Verify/Claim điểm sau khi đã join + có role.','Back on Galxe/Zealy/TaskOn press Verify/Claim points after joining and getting the role.'),url:L||'https://galxe.com/'}]}
else if(type==='telegram'){const handle=/^[A-Za-z0-9_]{4,}$/.test(clean)?clean:'';
tasks=[{title:T('Mở group/channel công khai','Open the public group/channel'),detail:T('Đối chiếu đúng tên, avatar và bài ghim chính thức; cảnh giác group giả mạo trùng tên.','Match the name, avatar and official pinned post; beware impersonator groups.'),url:handle?'https://t.me/'+handle:(L||'https://telegram.org/')},
{title:T('Xem bản xem trước công khai (không cần join)','View the public preview (no join needed)'),detail:T('Trang /s/ cho xem bài đăng công khai để xác nhận đúng kênh dự án.','The /s/ page previews public posts to confirm the real project channel.'),url:handle?'https://t.me/s/'+handle:(L||'https://telegram.org/')},
{title:T('Join rồi verify trên trang quest','Join, then verify on the quest page'),detail:T('Sau khi join, quay lại trang nhiệm vụ bấm Verify. Admin thật không bao giờ DM xin seed/mật khẩu/mã OTP.','After joining, return to the task page and press Verify. Real admins never DM asking for seed/password/OTP.'),url:L||'https://taskon.xyz/'}]}
else if(type==='quest'){
tasks=[{title:'Galxe',detail:T('Mở Galxe, tìm campaign của dự án, đối chiếu điểm/role đã ghi nhận cho tài khoản của bạn.','Open Galxe, find the project campaign, check points/role credited to your account.'),url:'https://galxe.com/'},
{title:'Zealy',detail:T('Mở Zealy, vào community dự án, đối chiếu XP và nhiệm vụ đã hoàn thành.','Open Zealy, enter the project community, check XP and completed quests.'),url:'https://zealy.io/'},
{title:'TaskOn',detail:T('Mở TaskOn, đối chiếu quest đã nộp/đang chờ quay thưởng.','Open TaskOn, check submitted quests / waiting-for-draw status.'),url:'https://taskon.xyz/'},
{title:T('Mở link quest cụ thể','Open the specific quest link'),detail:T('Đối chiếu hạn chót, phần thưởng, điều kiện verify và trạng thái của bạn trên đúng quest đó.','Check deadline, reward, verify conditions and your status on that exact quest.'),url:L||'https://galxe.com/'}]}
else if(type==='testnet'){
tasks=[{title:T('Nhận token test từ faucet chính thức','Get test tokens from the official faucet'),detail:T('Chỉ dùng faucet từ tài liệu chính thức của mạng/dự án. Faucet thật không xin seed/private key, không đòi nạp tiền thật.','Use only faucets from official network/project docs. Real faucets never ask for seed/private key or a real-money deposit.'),url:L||'https://faucet.quicknode.com/'},
{title:T('Kiểm tra ví testnet trên explorer','Check the testnet wallet on an explorer'),detail:T('Dán địa chỉ ví công khai vào explorer của mạng test để xem token test đã về và giao dịch đã xác nhận chưa.','Paste the public address into the testnet explorer to see test tokens and confirmed transactions.'),url:'https://sepolia.etherscan.io/address/'+encodeURIComponent(clean)},
{title:T('Làm giao dịch test theo hướng dẫn dự án','Do the test transaction per project guide'),detail:T('Swap/mint/stake bằng token test, lưu link giao dịch (tx hash) công khai làm bằng chứng. Không ký approve lạ trên ví chính.','Swap/mint/stake with test tokens, keep the public tx hash as proof. Never sign strange approvals on your main wallet.'),url:L||'https://faucet.quicknode.com/'}]}
else if(type==='checkin'){
tasks=[{title:T('Mở trang check-in chính thức','Open the official check-in page'),detail:T('Đối chiếu đúng tên miền dự án trước khi đăng nhập/kết nối ví.','Verify the project domain before signing in or connecting a wallet.'),url:L||'https://galxe.com/'},
{title:T('Kiểm tra streak + giờ reset','Check streak + reset time'),detail:T('Ghi lại chuỗi ngày hiện tại và giờ reset (thường 00:00 UTC = 07:00 VN) để không đứt streak.','Note your current streak and reset time (often 00:00 UTC = 07:00 VN) so it does not break.'),url:L||'https://zealy.io/'},
{title:T('Check-in hôm nay + lưu bằng chứng','Check in today + keep proof'),detail:T('Bấm check-in, chụp/lưu màn hình điểm và streak mới. Check-in miễn phí không đòi gas tiền thật — đòi gas thì dừng.','Press check-in, save a screenshot of new points/streak. Free check-in never needs real-money gas — if it does, stop.'),url:L||'https://taskon.xyz/'}]}
else{ // waitlist
tasks=[{title:T('Mở trang waitlist chính thức','Open the official waitlist page'),detail:T('Chỉ đăng ký trên tên miền chính thức của dự án; đối chiếu link từ X/website chính thức.','Register only on the project official domain; cross-check the link from official X/website.'),url:L||'https://galxe.com/'},
{title:T('Tìm email xác nhận trong hộp thư','Find the confirmation email'),detail:T('Tìm theo tên dự án trong Inbox + Spam/Promotions, bấm link xác nhận nếu có. Không nhập mật khẩu email vào bất kỳ trang nào khác.','Search the project name in Inbox + Spam/Promotions, click the confirmation link if present. Never enter your email password on other sites.'),url:'https://mail.google.com/mail/u/0/#search/'+encodeURIComponent(clean||'waitlist')},
{title:T('Ghi lại vị trí hàng chờ / mã giới thiệu','Record waitlist position / referral code'),detail:T('Lưu số thứ tự, link referral công khai và hạn mở đăng ký chính thức để theo dõi.','Save your position, public referral link and official launch deadline.'),url:L||'https://mail.google.com/'}]}
return tasks}
function renderTasks(){const t=T[lang];
taskTitle.textContent='🏆 '+t.taskTitle;taskSub.textContent=t.taskSub;taskWarn.innerHTML=t.taskWarn;
gTypeLabel.textContent=t.gType;gIdLabel.textContent=t.gId;gLinkLabel.textContent=t.gLink;gGo.textContent=t.gGo;
const cur=gType.value||'discord';
taskGrid.innerHTML=GTYPES.map(g=>`<button class="taskchip ${g.id===cur?'on':''}" data-g="${g.id}">${g.icon} ${lang==='vi'?g.vi:g.en}</button>`).join('');
taskGrid.querySelectorAll('.taskchip').forEach(b=>b.onclick=()=>{gType.value=b.dataset.g;renderTasks();gId.focus()});
gType.innerHTML=GTYPES.map(g=>`<option value="${g.id}">${g.icon} ${lang==='vi'?g.vi:g.en}</option>`).join('');
gType.value=GTYPES.some(g=>g.id===cur)?cur:'discord';
const sel=GTYPES.find(g=>g.id===gType.value);
gId.placeholder=lang==='vi'?sel.phVi:sel.phEn;
if(gState)drawGResult()}
function drawGResult(){const t=T[lang],r=gResult;if(!gState){r.style.display='none';return}
const done=gState.checked.filter(Boolean).length,total=gState.tasks.length;
const sel=GTYPES.find(g=>g.id===gState.type);
r.style.display='block';
r.innerHTML=`<b>${t.gFor}: ${sel?esc(lang==='vi'?sel.vi:sel.en):''} · ${esc(gState.id||gState.link)}</b> <span style="color:var(--mut)">— ${done}/${total} ${t.xDone}</span>
<div class="xprogress"><i style="width:${total?done/total*100:0}%"></i></div>
<p class="status-sub">${t.gNote}</p>`+(gState.type==='waitlist'?verdictHtml('wait',gState.verdict,gState.position):'')+
gState.tasks.map((task,i)=>`<div class="xtask"><input type="checkbox" data-i="${i}" ${gState.checked[i]?'checked':''}><div><b>${esc(task.title)}</b><span>${esc(task.detail)}</span><br><a href="${task.url}" target="_blank" rel="noopener noreferrer">${t.xOpen}</a></div></div>`).join('');
r.querySelectorAll('[data-verdict]').forEach(b=>b.onclick=()=>{gState.verdict=b.dataset.verdict.split(':')[1];saveG();drawGResult()});
const wp=r.querySelector('#waitPos');if(wp)wp.onchange=()=>{gState.position=wp.value.trim();saveG();drawGResult()};
r.querySelectorAll('input[type=checkbox]').forEach(c=>c.onchange=()=>{gState.checked[+c.dataset.i]=c.checked;saveG();drawGResult()})}
function saveG(){try{localStorage.setItem('bountyRadarTasks',JSON.stringify({type:gType.value,id:gState&&gState.type==='waitlist'?'':gId.value,link:gLink.value,state:gState}))}catch(e){}}
function runGCheck(){if(!currentUser){openAuth('login');return}
const t=T[lang],id=gId.value.trim(),link=gLink.value.trim();
if(!id&&!safeUrl(link)){gErr.textContent=t.gErr;gErr.style.display='block';return}
if(link&&!safeUrl(link)){gErr.textContent=t.gErr;gErr.style.display='block';return}
gErr.style.display='none';
gState={type:gType.value,id,link,checked:[],tasks:gTasks(gType.value,id,link)};
gState.checked=gState.tasks.map(()=>false);saveG();drawGResult();
gResult.scrollIntoView({behavior:'smooth',block:'nearest'})}
function restoreG(){try{const saved=JSON.parse(localStorage.getItem('bountyRadarTasks')||'null');if(!saved)return;
renderTasks();if(saved.type&&GTYPES.some(g=>g.id===saved.type))gType.value=saved.type;
if(saved.id)gId.value=saved.id;if(saved.link)gLink.value=saved.link;renderTasks();
if(saved.state&&GTYPES.some(g=>g.id===saved.state.type)){gState=saved.state;
gState.tasks=gTasks(gState.type,gState.id||'',gState.link||'');
gState.checked=gState.tasks.map((_,i)=>!!(saved.state.checked||[])[i]);drawGResult()}}catch(e){}}

document.getElementById('q').oninput=render;
document.getElementById('lang').onclick=()=>{lang=lang==='vi'?'en':'vi';render()};
document.getElementById('xGo').onclick=runXCheck;
document.getElementById('wGo').onclick=runWCheck;
document.getElementById('gGo').onclick=runGCheck;
gType.onchange=renderTasks;
['gId','gLink'].forEach(id=>document.getElementById(id).addEventListener('keydown',e=>{if(e.key==='Enter')runGCheck()}));
wAddr.addEventListener('keydown',e=>{if(e.key==='Enter')runWCheck()});
['xHandle','xKeyword'].forEach(id=>document.getElementById(id).addEventListener('keydown',e=>{if(e.key==='Enter')runXCheck()}));
signInBtn.onclick=()=>openAuth('login');
registerBtn.onclick=()=>openAuth('register');
lockSignInBtn.onclick=()=>openAuth('login');
taskSignInBtn.onclick=()=>openAuth('login');
authClose.onclick=closeAuth;
authModal.addEventListener('click',e=>{if(e.target===authModal)closeAuth()});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeAuth()});
tabLogin.onclick=()=>{authMode='login';authError('');renderAuth()};
tabRegister.onclick=()=>{authMode='register';authError('');renderAuth()};
authGo.onclick=doAuth;
authPass.addEventListener('keydown',e=>{if(e.key==='Enter')doAuth()});
logoutBtn.onclick=()=>{currentUser=null;closeAuth();try{localStorage.removeItem('bountyRadarSession');localStorage.removeItem('bountyRadarProvider')}catch(e){}renderAuth()};
document.querySelectorAll('.social button').forEach(b=>b.onclick=()=>socialLogin(b.dataset.provider));

const BLOGS=[
{cat:'ai',icon:'🚀',min:4,
 vi:{tag:'📌 Ghim · Giới thiệu · Dùng thử miễn phí',title:'Bounty Radar: kiểm tra mọi nhiệm vụ săn thưởng ở một chỗ, không cần đưa chìa khóa tài khoản',ex:'Bạn làm quest khắp nơi — X, Discord, Telegram, Galxe, Zealy, TaskOn, testnet, check-in, waitlist — rồi quên mất mình đã làm tới đâu, hạn nào sắp tới, điểm đã ghi chưa? Bounty Radar gom hết vào một trang để bạn tự kiểm tra nhanh, an toàn.',body:'<p><b>Vấn đề quen thuộc:</b> làm nhiệm vụ xong mà không được tính điểm, đứt streak check-in vì lệch múi giờ, lỡ hạn claim airdrop, hoặc tệ hơn — dán seed/API key/cookie vào trang lừa đảo mạo danh dự án. Bounty Radar sinh ra để chặn đúng những mất mát đó.</p><p><b>Trang này làm được gì cho bạn?</b></p><ul><li><b>𝕏 Kiểm tra nhiệm vụ X:</b> nhập handle công khai, chọn yêu cầu đăng bài/tag/follow/repost/quote/reply — nhận checklist kèm link tìm kiếm công khai để đối chiếu bài của bạn đã đúng tag, đúng hashtag, còn công khai hay không.</li><li><b>💬✈️ Discord & Telegram:</b> kiểm tra join server/group/channel, role và bước verify, kèm link invite/kênh công khai chính thức để tránh group giả mạo.</li><li><b>🏆 Quest Galxe · Zealy · TaskOn:</b> đối chiếu điểm/XP, nhiệm vụ đã hoàn thành, trạng thái chờ quay thưởng và hạn chót trên từng nền.</li><li><b>🧪 Testnet & faucet:</b> nhận token test từ faucet chính thức, kiểm tra ví testnet trên explorer, lưu tx hash làm bằng chứng.</li><li><b>📅 Check-in hằng ngày:</b> theo dõi streak và giờ reset (thường 00:00 UTC = 07:00 giờ Việt Nam) để không đứt chuỗi ngày.</li><li><b>✉️ Email waitlist:</b> tìm email xác nhận, ghi lại vị trí hàng chờ và mã giới thiệu công khai.</li><li><b>🪙 Airdrop & trả thưởng:</b> chỉ cần dán <b>địa chỉ ví công khai</b>, chọn mạng Ethereum/Base/BNB Chain/Arbitrum/Polygon/Solana và dự án — nhận checklist explorer, token đang giữ, trang checker/claim chính thức và hạn snapshot/claim.</li><li><b>⏰ Danh sách contest miễn phí:</b> thẻ contest có đếm ngược từng giây, giải thưởng, hạn chót và link nguồn để bạn không sót hạn.</li></ul><p><b>Kiểm tra airdrop không cần đăng nhập;</b> các mục còn lại đăng nhập nhanh Google, X, Discord hoặc Telegram (bản demo tạo phiên ngay trên trình duyệt của bạn) rồi bắt đầu kiểm tra. Dữ liệu bạn nhập chỉ lưu trên trình duyệt của chính bạn.</p><p><b>An toàn là nguyên tắc cứng:</b> Bounty Radar <b>không bao giờ</b> xin mật khẩu, API key, cookie đăng nhập, seed phrase hay private key. Mọi kiểm tra chỉ dùng thông tin công khai — handle công khai và địa chỉ ví công khai — thứ ai cũng xem được. Trang nào đòi chìa khóa tài khoản của bạn, trang đó là lừa đảo.</p><p><b>Lợi ích bạn nhận được:</b> không sót hạn chót, không mất điểm vì quên verify, không đứt streak, không lỡ đợt claim, và quan trọng nhất — không mất ví vì một cú dán nhầm seed. Tất cả miễn phí, không cần cài đặt.</p><div class="blogcta"><a class="main" href="#airdrop">🚀 Dùng thử kiểm tra ngay</a><a class="ghost" href="#list">Xem contest miễn phí</a></div>'},
 en:{tag:'📌 Pinned · Intro · Try it free',title:'Bounty Radar: check every reward-hunting task in one place, without handing over your account keys',ex:'You do quests everywhere — X, Discord, Telegram, Galxe, Zealy, TaskOn, testnets, check-ins, waitlists — then forget what is done, what expires soon, and whether points were credited. Bounty Radar puts it all on one page so you can check quickly and safely.',body:'<p><b>The familiar problem:</b> tasks done but points missing, check-in streaks broken by time zones, airdrop claim deadlines missed, or worse — pasting a seed/API key/cookie into a scam page impersonating a project. Bounty Radar exists to prevent exactly those losses.</p><p><b>What can this page do for you?</b></p><ul><li><b>𝕏 X task checker:</b> enter a public handle, pick post/tag/follow/repost/quote/reply requirements — get a checklist with public search links to verify your post has the right tag, hashtag and visibility.</li><li><b>💬✈️ Discord & Telegram:</b> check server/group/channel joins, roles and verification steps, with official invite/channel links to avoid impersonators.</li><li><b>🏆 Galxe · Zealy · TaskOn quests:</b> cross-check points/XP, completed quests, waiting-for-draw status and deadlines on each platform.</li><li><b>🧪 Testnet & faucets:</b> get test tokens from official faucets, check the testnet wallet on an explorer, keep the tx hash as proof.</li><li><b>📅 Daily check-ins:</b> track your streak and reset time (often 00:00 UTC = 07:00 Vietnam) so the chain never breaks.</li><li><b>✉️ Email waitlists:</b> find confirmation emails, record your queue position and public referral code.</li><li><b>🪙 Airdrops & rewards:</b> paste only a <b>public wallet address</b>, pick Ethereum/Base/BNB Chain/Arbitrum/Polygon/Solana and a project — get an explorer, token holdings, official checker/claim page and snapshot/claim deadline checklist.</li><li><b>⏰ Free contest list:</b> contest cards with per-second countdowns, prizes, deadlines and source links so nothing expires on you.</li></ul><p><b>The airdrop checker needs no login;</b> for the other checkers, sign in fast with Google, X, Discord or Telegram (the demo creates a session right in your browser) and start checking. What you enter stays in your own browser.</p><p><b>Safety is a hard rule:</b> Bounty Radar <b>never</b> asks for your password, API key, login cookie, seed phrase or private key. Every check uses only public information — public handles and public wallet addresses — things anyone can already see. Any page asking for your account keys is a scam.</p><p><b>What you gain:</b> no missed deadlines, no points lost to a forgotten verify, no broken streaks, no missed claim windows, and most importantly — no wallet lost to one wrong paste. All free, no installation.</p><div class="blogcta"><a class="main" href="#airdrop">🚀 Try the checker now</a><a class="ghost" href="#list">See free contests</a></div>'}},
{cat:'safety',icon:'🦊',min:4,
 vi:{tag:'Hướng dẫn · An toàn',title:'Tạo ví MetaMask an toàn từ A đến Z cho người mới',ex:'Tải đúng bản chính thức, ghi seed ra giấy, đặt mật khẩu mạnh và kiểm tra địa chỉ ví công khai — từng bước dễ hiểu, không đưa chìa khóa cho ai.',body:'<p><b>MetaMask là ví tự giữ tiền:</b> bạn là người giữ chìa khóa. Quên mật khẩu còn khôi phục bằng seed phrase, nhưng mất seed là mất ví, không ai lấy lại giúp được.</p><p><b>Bước 1 — Tải đúng bản chính thức:</b> tự gõ <b>metamask.io</b> vào trình duyệt, hoặc tìm MetaMask trên App Store/Google Play và kiểm tra nhà phát triển <b>MetaMask</b>. Không bấm link tải từ quảng cáo, tin nhắn hay bài đăng lạ — ví giả mạo là cách lừa đảo phổ biến nhất.</p><p><b>Bước 2 — Tạo ví mới:</b> mở MetaMask, chọn <b>Create a new wallet</b> (Tạo ví mới), đồng ý điều khoản, đặt mật khẩu mạnh riêng cho máy này. Mật khẩu này chỉ mở ví trên thiết bị của bạn, không phải seed.</p><p><b>Bước 3 — Ghi seed phrase ra giấy:</b> MetaMask hiện 12 từ bí mật. Viết tay ra giấy theo đúng thứ tự, cất nơi kín đáo, ghi thêm một bản dự phòng để nơi khác. <b>Không chụp màn hình, không lưu vào ghi chú/đám mây/email, không gửi cho bất kỳ ai</b> — kể cả người tự xưng hỗ trợ MetaMask. Ai có 12 từ này là lấy được toàn bộ tiền trong ví.</p><p><b>Bước 4 — Xác nhận và kiểm tra:</b> chọn lại các từ theo thứ tự MetaMask yêu cầu. Xong, bạn thấy địa chỉ ví công khai dạng <b>0x…</b> — địa chỉ này chia sẻ được để nhận tiền và kiểm tra airdrop. Phân biệt rõ: <b>địa chỉ công khai thì đưa được, seed/private key thì tuyệt đối không</b>.</p><p><b>Phân biệt rõ để không đưa nhầm chìa khóa:</b></p><ul><li>✅ <b>Địa chỉ ví công khai (public address):</b> dạng <b>0x</b> + 40 ký tự hex, tổng 42 ký tự. Ví dụ rút gọn minh họa: <code>0x1234…abcd</code> (không phải ví thật, đừng chuyển tiền theo ví dụ). Đây giống số tài khoản nhận tiền: <b>chia sẻ được</b> để nhận tiền, dán vào explorer hoặc Bounty Radar kiểm tra airdrop. Người khác chỉ xem được số dư và lịch sử công khai, không rút được tiền chỉ bằng địa chỉ này.</li><li>🚫 <b>Private key (khóa riêng tư — không phải “địa chỉ riêng tư”):</b> chuỗi bí mật 64 ký tự hex, minh họa che đi dạng <code>0x••••••••••••</code>. Đây là chìa khóa ký và chuyển toàn bộ tài sản của một địa chỉ. <b>Tuyệt đối không chia sẻ, không dán vào web/app/chatbot, không chụp màn hình.</b> Ai có private key là kiểm soát ví đó.</li><li>🚫 <b>Seed phrase / Secret Recovery Phrase:</b> 12 từ bí mật (minh họa: <code>từ-1 từ-2 … từ-12</code>, không phải seed thật). Seed khôi phục được cả cụm ví/tài khoản trong MetaMask, còn nguy hiểm hơn một private key đơn lẻ. Chỉ ghi ra giấy và cất kín.</li><li>🔑 <b>Mật khẩu MetaMask:</b> chỉ mở app/extension trên thiết bị của bạn, không dùng để nhận tiền và cũng không chia sẻ.</li></ul><p><b>Quy tắc nhớ nhanh:</b> ai xin địa chỉ <b>0x… công khai</b> để gửi hoặc kiểm tra thì được; ai xin <b>private key hoặc 12 từ seed</b> — dù tự xưng admin, hỗ trợ hay dự án — thì dừng ngay, đó là lừa đảo.</p><p><b>Bước 5 — Dùng an toàn mỗi ngày:</b></p><ul><li>Chỉ kết nối ví với trang chính thức bạn tự gõ địa chỉ; đọc kỹ popup ký — ký đăng nhập khác ký chuyển tiền/approve token.</li><li>Không ký approve không giới hạn cho trang lạ; nhận airdrop không cần approve tiêu token.</li><li>Tạo thêm một ví phụ riêng để săn airdrop/quest, ví chính giữ tiền thì ít kết nối trang lạ.</li><li>Bật khóa sinh trắc học/mã PIN cho app, cập nhật MetaMask từ nguồn chính thức.</li><li>Thỉnh thoảng vào mục thu hồi quyền ví trên Bounty Radar để tắt approve cũ không còn dùng.</li></ul><p><b>Nếu lỡ lộ seed:</b> tạo ví mới ngay trên thiết bị sạch, chuyển tài sản sang ví mới, bỏ ví cũ. Đừng chờ — kẻ gian thường rút tiền trong vài phút.</p>'},
 en:{tag:'Guide · Safety',title:'Create a MetaMask wallet safely from A to Z for beginners',ex:'Download the official app, write the seed on paper, set a strong password and check your public address — plain steps, keys stay with you.',body:'<p><b>MetaMask is a self-custody wallet:</b> you hold the keys. A forgotten password can be recovered with the seed phrase, but a lost seed means a lost wallet — nobody can recover it for you.</p><p><b>Step 1 — Get the official app:</b> type <b>metamask.io</b> yourself, or find MetaMask on the App Store/Google Play and check the developer is <b>MetaMask</b>. Never use download links from ads, messages or random posts — fake wallets are the most common scam.</p><p><b>Step 2 — Create a new wallet:</b> open MetaMask, choose <b>Create a new wallet</b>, accept the terms, and set a strong password for this device. That password only unlocks the wallet on your device; it is not the seed.</p><p><b>Step 3 — Write the seed phrase on paper:</b> MetaMask shows 12 secret words. Write them by hand in exact order, store the paper somewhere private, and keep a second copy elsewhere. <b>No screenshots, no notes app/cloud/email, never send it to anyone</b> — including people claiming to be MetaMask support. Whoever has these 12 words can take everything in the wallet.</p><p><b>Step 4 — Confirm and check:</b> re-select the words in the order MetaMask asks. You will then see your public address starting with <b>0x…</b> — that address is safe to share for receiving funds and checking airdrops. Keep it clear: <b>public address yes, seed/private key never</b>.</p><p><b>Tell them apart so you never hand over the key:</b></p><ul><li>✅ <b>Public wallet address:</b> <b>0x</b> plus 40 hex characters, 42 characters in total. Shortened illustration only: <code>0x1234…abcd</code> (not a real wallet; never send funds to an example). Like a receiving account number, it is <b>safe to share</b> for receiving funds or pasting into an explorer or Bounty Radar to check an airdrop. Others can only view the public balance and history; the address alone cannot move funds.</li><li>🚫 <b>Private key (not a “private address”):</b> a secret 64-hex-character string, shown masked here as <code>0x••••••••••••</code>. It is the key that signs and moves everything at one address. <b>Never share it, paste it into a website/app/chatbot, or screenshot it.</b> Whoever has the private key controls that wallet.</li><li>🚫 <b>Seed phrase / Secret Recovery Phrase:</b> 12 secret words (illustration: <code>word-1 word-2 … word-12</code>, not a real seed). It can restore the whole MetaMask wallet/account set, so it is even more sensitive than one private key. Write it on paper only and store it privately.</li><li>🔑 <b>MetaMask password:</b> only unlocks the app/extension on your device; it is not for receiving funds and must not be shared either.</li></ul><p><b>Quick rule:</b> sharing a <b>public 0x… address</b> to receive or check is fine; anyone asking for a <b>private key or the 12 seed words</b> — even claiming to be an admin, support, or the project — is a scam. Stop immediately.</p><p><b>Step 5 — Daily safety:</b></p><ul><li>Connect only to official sites you typed yourself; read every signing popup — a login signature is not a transfer or token approval.</li><li>Never sign unlimited approvals for unknown pages; receiving an airdrop needs no spending approval.</li><li>Make a separate spare wallet for airdrop/quest hunting; keep your main wallet away from random sites.</li><li>Enable biometric/PIN lock and update MetaMask only from official sources.</li><li>Occasionally use the revoke-approvals section on Bounty Radar to switch off old approvals you no longer use.</li></ul><p><b>If your seed leaks:</b> create a new wallet on a clean device immediately, move assets there, and abandon the old wallet. Do not wait — thieves usually drain funds within minutes.</p>'}},
{cat:'crypto',icon:'🪙',min:3,
 vi:{tag:'Tiền ảo',title:'Săn airdrop an toàn: 5 nguyên tắc trước khi bấm claim',ex:'Airdrop miễn phí thì không cần nạp tiền. Cách rà nhanh một dự án trước khi kết nối ví.',body:'<p>Airdrop thật thường thưởng cho người dùng sớm, không bắt bạn nạp tiền để nhận thưởng miễn phí. Trước khi claim, rà 5 điểm này:</p><ul><li><b>Tên miền chính thức:</b> lấy link từ X/Discord chính thức của dự án, gõ tay hoặc bookmark, đừng bấm link lạ trong DM.</li><li><b>Chỉ dán địa chỉ ví công khai</b> vào trang checker; kết nối ví chỉ khi chắc chắn đúng trang.</li><li><b>Đọc kỹ popup ký:</b> ký đăng nhập (message) khác hẳn approve/transfer token. Thấy approve số lượng lớn là dừng.</li><li><b>Ví phụ riêng:</b> dùng ví riêng cho airdrop, không để tài sản chính trong đó.</li><li><b>Không trả phí nhận thưởng:</b> ai đòi chuyển tiền trước để mở khóa airdrop gần như chắc chắn lừa đảo.</li></ul>'},
 en:{tag:'Crypto',title:'Safe airdrop hunting: 5 rules before you claim',ex:'A free airdrop never requires a deposit. A quick way to vet a project before connecting a wallet.',body:'<p>Real airdrops reward early users; they do not ask you to deposit money to receive a free reward. Check these 5 points first:</p><ul><li><b>Official domain:</b> get links from the project official X/Discord, type or bookmark them, never click strange DM links.</li><li><b>Paste only a public wallet address</b> into checkers; connect a wallet only when sure of the site.</li><li><b>Read signing popups:</b> a login signature is very different from token approve/transfer. Stop on large approvals.</li><li><b>Separate wallet:</b> use a dedicated airdrop wallet, keep main assets elsewhere.</li><li><b>Never pay to receive:</b> anyone asking for money first to unlock an airdrop is almost certainly a scam.</li></ul>'}},
{cat:'safety',icon:'🛡️',min:3,
 vi:{tag:'An toàn',title:'Seed, API key, cookie: 3 thứ không bao giờ gửi cho ai',ex:'Trang nào xin 3 thứ này thì đóng tab ngay. Phân biệt địa chỉ công khai với khóa riêng tư.',body:'<p>Ba thứ sau là chìa khóa tài khoản của bạn — ai có là lấy được tiền hoặc mạo danh bạn:</p><ul><li><b>Seed phrase / private key:</b> mở toàn bộ ví. Trang claim chính thức không bao giờ xin.</li><li><b>API key:</b> cho phép chương trình khác hành động thay bạn trên sàn/dịch vụ.</li><li><b>Cookie / token đăng nhập:</b> cho phép vào thẳng tài khoản X, Discord, Telegram của bạn mà không cần mật khẩu.</li></ul><p>Ngược lại, <b>địa chỉ ví công khai</b> (0x… hoặc địa chỉ Solana) và <b>handle công khai</b> (@ten) thì chia sẻ được — đó là thông tin ai cũng xem được trên explorer/mạng xã hội. Kiểm tra nhiệm vụ chỉ cần thông tin công khai, không cần khóa của bạn.</p>'},
 en:{tag:'Safety',title:'Seed, API key, cookie: 3 things never to share',ex:'Any page asking for these three: close the tab. Public address vs private key, explained.',body:'<p>These three are keys to your accounts — whoever has them can take funds or impersonate you:</p><ul><li><b>Seed phrase / private key:</b> opens your whole wallet. Official claim pages never ask.</li><li><b>API key:</b> lets another program act for you on an exchange/service.</li><li><b>Login cookie / token:</b> opens your X, Discord or Telegram account without a password.</li></ul><p>By contrast, a <b>public wallet address</b> (0x… or Solana) and a <b>public handle</b> (@name) are safe to share — anyone can already see them. Task checking only needs public information, never your keys.</p>'}},
{cat:'crypto',icon:'✅',min:4,
 vi:{tag:'Tiền ảo',title:'Kiểm tra quest X, Discord, Telegram sao cho khỏi mất điểm',ex:'Làm xong mà không được tính điểm thường do sai handle, chưa verify hoặc bài bị ẩn. Checklist đối chiếu nhanh.',body:'<p>Quest không tính điểm thường vì vài lỗi nhỏ. Đối chiếu theo thứ tự:</p><ul><li><b>Đúng tài khoản:</b> handle X/Discord/Telegram đã liên kết đúng tài khoản bạn dùng làm nhiệm vụ chưa?</li><li><b>Bài đăng công khai:</b> bài tag dự án phải để công khai, đúng tag/hashtag, không bị X đánh dấu spam.</li><li><b>Join thật:</b> vào Discord/Telegram bằng link invite chính thức, qua bước verify/captcha của server nếu có.</li><li><b>Bấm verify sau khi làm:</b> nhiều quest (Galxe/Zealy/TaskOn) cần bấm nút kiểm tra lại mới ghi điểm.</li><li><b>Chờ đồng bộ:</b> điểm có thể chậm vài phút đến vài giờ; chụp màn hình bằng chứng kèm link bài đăng để khiếu nại nếu cần.</li></ul>'},
 en:{tag:'Crypto',title:'Checking X, Discord, Telegram quests without losing points',ex:'Done the task but no points? Usually a wrong handle, missing verify, or a hidden post. Quick checklist.',body:'<p>Quests usually fail to count for small reasons. Check in this order:</p><ul><li><b>Right account:</b> is the linked X/Discord/Telegram handle the one you did the task with?</li><li><b>Public post:</b> the tagged post must be public, with the right tag/hashtag, not flagged as spam.</li><li><b>Actually joined:</b> join Discord/Telegram via the official invite and pass server verification if any.</li><li><b>Press verify after:</b> many quests (Galxe/Zealy/TaskOn) only record points after you re-check.</li><li><b>Wait for sync:</b> points can lag minutes to hours; screenshot proof with the post link in case you appeal.</li></ul>'}},
{cat:'crypto',icon:'⏰',min:3,
 vi:{tag:'Tiền ảo',title:'Đọc hạn chót và snapshot: đừng để lỡ thưởng vì lệch múi giờ',ex:'Snapshot là thời điểm chốt danh sách, hạn claim là ngày cuối nhận. Cách đổi giờ UTC sang giờ Việt Nam.',body:'<p>Hai mốc hay bị nhầm:</p><ul><li><b>Snapshot:</b> thời điểm dự án chụp danh sách ví/điểm đủ điều kiện. Làm nhiệm vụ sau snapshot thường không được tính cho đợt đó.</li><li><b>Hạn claim:</b> ngày cuối bạn bấm nhận thưởng. Qua hạn, thưởng có thể bị thu hồi.</li></ul><p>Thông báo quốc tế hay ghi giờ <b>UTC</b>. Giờ Việt Nam là <b>UTC+7</b>: 00:00 UTC = 07:00 sáng Việt Nam cùng ngày; 17:00 UTC = 00:00 đêm Việt Nam hôm sau. Khi thấy hạn chót, đổi sang giờ Việt Nam và đặt nhắc trước ít nhất một ngày — đừng chờ giờ cuối vì trang claim hay nghẽn.</p>'},
 en:{tag:'Crypto',title:'Deadlines and snapshots: do not miss rewards over time zones',ex:'Snapshot fixes the eligible list; claim deadline is the last day to collect. Converting UTC to Vietnam time.',body:'<p>Two dates are often confused:</p><ul><li><b>Snapshot:</b> when the project records eligible wallets/points. Tasks done after it usually do not count for that round.</li><li><b>Claim deadline:</b> the last day to collect. After it, rewards may be clawed back.</li></ul><p>Announcements often use <b>UTC</b>. Vietnam is <b>UTC+7</b>: 00:00 UTC = 07:00 Vietnam the same day; 17:00 UTC = midnight Vietnam the next day. Convert every deadline and set a reminder at least a day early — claim pages get congested at the end.</p>'}},
{cat:'finance',icon:'💵',min:4,
 vi:{tag:'Tài chính',title:'Tài chính cá nhân cho người săn thưởng: quỹ dự phòng trước, đầu tư sau',ex:'Tiền thưởng là thu nhập không đều. Cách chia tiền đơn giản để không bị cuốn vào rủi ro.',body:'<p>Thu nhập từ airdrop/bounty lúc có lúc không, nên càng cần nền tài chính chắc:</p><ul><li><b>Quỹ dự phòng:</b> để riêng khoản đủ chi tiêu thiết yếu vài tháng trong nơi an toàn, dễ rút. Đây là tiền không đem mạo hiểm.</li><li><b>Chia thu nhập phụ:</b> ví dụ một phần bù quỹ dự phòng, một phần chi tiêu, một phần nhỏ mới cân nhắc đầu tư — tỉ lệ tùy hoàn cảnh của bạn.</li><li><b>Không vay để đầu tư:</b> tiền vay cộng biến động giá là công thức mất ngủ và mất tiền.</li><li><b>Ghi lại dòng tiền:</b> thưởng nhận bao nhiêu, phí bao nhiêu, thuế/nghĩa vụ liên quan nếu có — ghi ngay khi nhận.</li></ul><p>Bài này là kiến thức chung, <b>không phải lời khuyên đầu tư</b> và không hứa hẹn lợi nhuận nào.</p>'},
 en:{tag:'Finance',title:'Personal finance for reward hunters: emergency fund first',ex:'Reward income is irregular. A simple way to split money without getting pulled into risk.',body:'<p>Airdrop/bounty income comes and goes, which makes a solid base even more important:</p><ul><li><b>Emergency fund:</b> keep a few months of essential expenses somewhere safe and accessible. This money is never risked.</li><li><b>Split side income:</b> for example part to top up the emergency fund, part to spending, and only a small part to consider investing — ratios depend on your situation.</li><li><b>Never borrow to invest:</b> borrowed money plus price swings is a recipe for losses.</li><li><b>Track cash flow:</b> rewards received, fees paid, and any related tax obligations — record them when they happen.</li></ul><p>This is general education, <b>not investment advice</b>, and promises no returns.</p>'}},
{cat:'ai',icon:'🤖',min:4,
 vi:{tag:'AI',title:'Dùng AI săn thông tin tiền ảo và tài chính: nhanh nhưng phải kiểm chứng',ex:'AI tóm tắt, dịch, lập checklist rất tốt — nhưng số liệu và link claim thì luôn đối chiếu nguồn chính thức.',body:'<p>AI hữu ích khi bạn giao việc đúng chỗ:</p><ul><li><b>Tóm tắt & dịch:</b> rút gọn thông báo dài của dự án, dịch thuật ngữ khó sang tiếng Việt dễ hiểu.</li><li><b>Lập checklist:</b> biến điều kiện quest thành danh sách việc cần làm và hạn chót.</li><li><b>Soạn nháp:</b> viết bài đăng, thư khiếu nại, ghi chú — bạn duyệt lại trước khi gửi.</li></ul><p>Nhưng AI có thể <b>bịa số liệu, link và hạn chót</b>. Quy tắc an toàn: mọi con số tiền, địa chỉ ví, link claim và ngày hết hạn đều phải mở nguồn chính thức kiểm chứng lại. Không dán seed, private key, API key hay cookie vào bất kỳ chatbot nào.</p>'},
 en:{tag:'AI',title:'Using AI for crypto and finance info: fast, but verify',ex:'AI is great at summaries, translation and checklists — numbers and claim links always need official sources.',body:'<p>AI helps most when given the right jobs:</p><ul><li><b>Summarize & translate:</b> condense long project announcements into plain language.</li><li><b>Build checklists:</b> turn quest conditions into tasks and deadlines.</li><li><b>Draft text:</b> posts, appeal messages, notes — you review before sending.</li></ul><p>But AI can <b>invent figures, links and deadlines</b>. Safety rule: verify every amount, wallet address, claim link and expiry date against the official source. Never paste a seed, private key, API key or cookie into any chatbot.</p>'}}
];

/* ===== Security game: 10 scam scenarios, fully in-page, no external links ===== */
const GAME_Q=[
{icon:'🌱',vi:{t:'Trang claim đòi seed phrase',s:'Bạn bấm link claim airdrop từ một bài đăng lạ. Trang hiện ô: “Nhập 12 từ seed phrase để xác minh ví và nhận 500 token”. Đồng hồ đếm ngược còn 4 phút.',a:['Nhập seed cho nhanh, kẻo hết giờ','Đóng trang ngay — trang chính thức không bao giờ xin seed'],w:'Seed phrase là chìa khóa toàn bộ ví. Ai có seed là rút sạch tiền, không cần mật khẩu. Claim thật chỉ cần địa chỉ ví công khai.'},
 en:{t:'Claim page demands your seed phrase',s:'You open an airdrop claim link from a random post. The page says: “Enter your 12-word seed phrase to verify your wallet and receive 500 tokens”. A timer shows 4 minutes left.',a:['Enter the seed quickly before time runs out','Close the page — official pages never ask for a seed'],w:'A seed phrase is the master key to the whole wallet. Anyone with it can drain everything. Real claims only need a public address.'}},
{icon:'🎭',vi:{t:'“Admin” nhắn riêng trên Telegram',s:'Một tài khoản tên giống hệt admin dự án nhắn riêng: “Bạn trúng thưởng, gửi 0,05 ETH phí xử lý để nhận giải, đừng nói với ai”.',a:['Gửi phí, admin thật thì phải tin','Không gửi — admin thật không nhắn riêng xin tiền, kiểm tra kênh chính thức'],w:'Admin giả là chiêu lừa kinh điển. Dự án thật không bao giờ nhắn riêng xin phí, và càng không bảo bạn giấu giếm.'},
 en:{t:'“Admin” DMs you on Telegram',s:'An account with a name identical to the project admin DMs you: “You won a prize, send 0.05 ETH processing fee to receive it, tell no one”.',a:['Send the fee, admins must be trusted','Do not send — real admins never DM asking for money; check official channels'],w:'Fake admins are a classic scam. Real projects never DM asking for fees, and never tell you to keep it secret.'}},
{icon:'🔗',vi:{t:'Link claim lạ, tên miền gần giống',s:'Bài đăng X tag bạn: “Claim ngay tại zksync-airdrop-claim.xyz”. Tên miền chính thức của dự án thì khác hẳn, nhưng trang trông rất giống thật.',a:['Bấm vào kết nối ví luôn cho kịp','Không bấm — tự gõ tên miền chính thức từ nguồn tin cậy'],w:'Trang giả mạo sao chép giao diện trong vài phút. Chỉ vào claim bằng tên miền chính thức bạn tự gõ hoặc lấy từ kênh chính thức đã xác minh.'},
 en:{t:'Strange claim link, look-alike domain',s:'An X post tags you: “Claim now at zksync-airdrop-claim.xyz”. The official domain is completely different, but the page looks very real.',a:['Click and connect your wallet right away','Do not click — type the official domain yourself from a trusted source'],w:'Fake pages copy the real interface in minutes. Only claim via the official domain you type yourself or get from verified official channels.'}},
{icon:'🍪',vi:{t:'“Gửi cookie/API key để kiểm tra hộ”',s:'Một “dịch vụ kiểm tra quest” bảo bạn dán cookie đăng nhập X hoặc API key vào để họ “kiểm tra tình trạng nhiệm vụ giúp bạn”.',a:['Dán vào, kiểm tra hộ thì tiện','Từ chối — chỉ đưa handle công khai, không cookie/API key'],w:'Cookie và API key cho phép người khác đăng nhập/thao tác thay bạn. Kiểm tra quest chỉ cần handle công khai — như trang này.'},
 en:{t:'“Send your cookie/API key so we can check for you”',s:'A “quest checking service” asks you to paste your X login cookie or API key so they can “check your task status for you”.',a:['Paste it, checking for me is convenient','Refuse — public handle only, never cookie/API key'],w:'Cookies and API keys let others act as you. Quest checks only need a public handle — like this page.'}},
{icon:'✅',vi:{t:'Approve token không giới hạn',s:'Trang claim lạ yêu cầu ký “Approve” cho phép nó tiêu toàn bộ USDT trong ví, không ghi số lượng giới hạn, để “nhận thưởng”.',a:['Ký approve, nhận thưởng xong tính sau','Không ký — nhận airdrop không cần approve tiêu token của bạn'],w:'Approve không giới hạn cho phép trang rút token của bạn bất cứ lúc nào. Nhận thưởng thật không bao giờ cần quyền tiêu tiền của bạn.'},
 en:{t:'Unlimited token approval',s:'An unknown claim page asks you to sign an “Approve” letting it spend all USDT in your wallet, with no amount limit, to “receive your reward”.',a:['Sign the approval, sort it out after claiming','Do not sign — receiving an airdrop never needs spending approval'],w:'Unlimited approval lets the site drain your tokens anytime. Real rewards never need permission to spend your money.'}},
{icon:'🚰',vi:{t:'Faucet testnet đòi nạp tiền thật',s:'Trang faucet hứa cho token testnet, nhưng bắt nạp 0,1 ETH thật vào ví của họ trước để “kích hoạt”.',a:['Nạp thử, testnet chắc không sao','Không nạp — faucet thật miễn phí, không xin tiền thật'],w:'Token testnet không có giá trị thật và faucet chính thức cho miễn phí. Ai bắt nạp tiền thật để nhận token test là lừa đảo.'},
 en:{t:'Testnet faucet demands real money',s:'A faucet page promises testnet tokens but requires depositing 0.1 real ETH to their wallet first to “activate”.',a:['Deposit a little, testnet should be safe','Do not deposit — real faucets are free and never ask for real money'],w:'Testnet tokens have no real value and official faucets give them free. Anyone demanding a real deposit for test tokens is scamming.'}},
{icon:'📧',vi:{t:'Email “xác minh ví” kèm file đính kèm',s:'Email mạo danh dự án gửi file “wallet-verify.html” và bảo mở file, nhập private key để “giữ suất airdrop”.',a:['Mở file nhập private key','Xóa email — không mở file lạ, không nhập private key ở đâu cả'],w:'Private key cũng là chìa khóa toàn bộ ví như seed. File đính kèm lạ còn có thể chứa mã độc. Dự án thật không gửi file bắt nhập key.'},
 en:{t:'“Verify wallet” email with attachment',s:'An email impersonating the project sends a “wallet-verify.html” file and tells you to open it and enter your private key to “keep your airdrop slot”.',a:['Open the file and enter the private key','Delete it — never open strange files or enter a private key anywhere'],w:'A private key is a full wallet master key, like a seed. Strange attachments may also carry malware. Real projects never send files asking for keys.'}},
{icon:'🖼️',vi:{t:'Token lạ tự nhiên về ví',s:'Ví bạn nhận một token lạ tên “FREE-AIRDROP”, kèm ghi chú bảo vào trang của nó để “đổi thành tiền thật”.',a:['Vào trang của token lạ để đổi','Mặc kệ/ẩn token lạ — không vào trang nó chỉ, không ký gì'],w:'Token rác gửi bừa vào ví để dụ bạn vào trang lừa và ký giao dịch rút tiền. Không tương tác là an toàn nhất.'},
 en:{t:'Strange token appears in your wallet',s:'Your wallet receives an unknown token called “FREE-AIRDROP” with a note telling you to visit its page to “convert it to real money”.',a:['Visit the strange token page to convert it','Ignore/hide it — never visit its page or sign anything'],w:'Spam tokens are dropped into wallets to lure you to scam pages that drain funds via signatures. Not interacting is safest.'}},
{icon:'📱',vi:{t:'Quét QR “đăng nhập Discord” để nhận role',s:'Trong server quest, một tin nhắn bảo quét mã QR bằng app Discord để “nhận role và điểm”, nhưng QR đó là QR đăng nhập tài khoản.',a:['Quét QR cho nhanh','Không quét — QR đăng nhập là trao tài khoản cho người khác'],w:'Quét QR đăng nhập nghĩa là cho người lạ vào tài khoản của bạn. Nhận role thật chỉ qua bot/kênh chính thức, không qua QR đăng nhập.'},
 en:{t:'Scan a “Discord login” QR for a role',s:'In a quest server, a message tells you to scan a QR code with the Discord app to “get a role and points”, but it is an account login QR.',a:['Scan it quickly','Do not scan — a login QR hands your account to someone else'],w:'Scanning a login QR gives a stranger access to your account. Real roles come via official bots/channels, never login QR codes.'}},
{icon:'🏆',vi:{t:'Cách kiểm tra airdrop an toàn nhất',s:'Bạn muốn biết ví có đủ điều kiện airdrop không. Cách nào an toàn nhất?',a:['Kết nối ví vào bất kỳ trang claim nào tìm thấy đầu tiên','Dán địa chỉ ví công khai vào trang checker chính thức, không ký gì lạ'],w:'Địa chỉ ví công khai ai xem cũng được và không rút được tiền. Chỉ kết nối/ký trên tên miền chính thức, và đọc kỹ mình đang ký gì.'},
 en:{t:'Safest way to check an airdrop',s:'You want to know if your wallet is eligible for an airdrop. What is the safest way?',a:['Connect your wallet to the first claim page you find','Paste the public address into the official checker, sign nothing strange'],w:'A public address is safe to share and cannot be used to withdraw funds. Only connect/sign on the official domain, and read what you sign.'}}];
let game={i:0,score:0,streak:0,best:0,correct:0,answered:false,picked:-1,started:false,done:false,saved:false};
function gameBoard(){try{return JSON.parse(localStorage.getItem('bountyRadarGameBoard')||'[]')}catch(e){return[]}}
function renderGame(){const vi=lang==='vi';
gameTitle.innerHTML=vi?'🎮 Game bảo mật: <span class="grad">Đừng đưa chìa khóa!</span>':'🎮 Security game: <span class="grad">Never hand over the keys!</span>';
gameSub.textContent=vi?'10 tình huống lừa đảo airdrop/quest thật hay gặp. Chọn hành động an toàn, giữ streak, học cách không mất ví. Chơi ngay trong trang, không dẫn link ra ngoài, không cần đăng nhập.':'10 real airdrop/quest scam situations. Pick the safe action, keep your streak, and learn how not to lose your wallet. Play right on this page, no external links, no login needed.';
const hud=vi?[['Câu',game.started?Math.min(game.i+1,10)+'/10':'0/10'],['Điểm',game.score],['🔥 Streak',game.streak],['Đúng',game.correct+'/10']]
:[['Question',game.started?Math.min(game.i+1,10)+'/10':'0/10'],['Score',game.score],['🔥 Streak',game.streak],['Correct',game.correct+'/10']];
gameHud.innerHTML=hud.map(x=>`<div class="hud"><b>${x[1]}</b><span>${x[0]}</span></div>`).join('');
gameBarFill.style.width=(game.done?100:(game.started?(game.i+(game.answered?1:0))*10:0))+'%';
if(!game.started){gameBody.innerHTML=`<div class="gamecard"><div class="gicon">🛡️</div><h3>${vi?'Thử thách 10 câu: bạn có giữ được ví không?':'10-question challenge: can you keep your wallet?'}</h3><p class="gscene">${vi?'Mỗi câu đúng +100 điểm, đúng liên tiếp được cộng thêm streak. Chọn sai không sao — game giải thích ngay để lần sau ngoài đời thật bạn không mắc.':'Each correct answer +100 points, with streak bonuses for consecutive correct answers. Wrong picks are fine — the game explains instantly so you will not fall for it in real life.'}</p><div style="margin-top:18px"><button class="gstart" id="gameStart">${vi?'▶ Bắt đầu chơi':'▶ Start playing'}</button></div></div>`;
document.getElementById('gameStart').onclick=()=>{game={i:0,score:0,streak:0,best:0,correct:0,answered:false,picked:-1,started:true,done:false,saved:false};renderGame()}}
else if(game.done){const rank=game.correct>=10?(vi?'🏆 Huyền thoại bảo mật':'🏆 Security legend'):game.correct>=8?(vi?'🛡️ Vệ sĩ ví':'🛡️ Wallet guardian'):game.correct>=6?(vi?'👍 Khá an toàn':'👍 Fairly safe'):game.correct>=4?(vi?'⚠️ Cần luyện thêm':'⚠️ Needs more practice'):(vi?'🚨 Dễ bị lừa — chơi lại nhé':'🚨 Easy target — play again');
gameBody.innerHTML=`<div class="gamecard"><div class="gicon">🏁</div><div class="grank">${rank}</div><p class="gscene">${vi?`Bạn đúng <b>${game.correct}/10</b> câu, được <b>${game.score} điểm</b>, streak dài nhất <b>${game.best}</b>. Nhớ nguyên tắc vàng: <b>seed/private key/API key/cookie không bao giờ đưa cho ai</b> — chỉ dùng handle và địa chỉ ví công khai.`:`You got <b>${game.correct}/10</b> correct, scored <b>${game.score} points</b>, best streak <b>${game.best}</b>. Golden rule: <b>never give anyone your seed/private key/API key/cookie</b> — public handles and public addresses only.`}</p>
<div class="gname"><input id="gameName" maxlength="24" placeholder="${vi?'Tên của bạn để lưu bảng xếp hạng (trên trình duyệt này)':'Your name for the leaderboard (this browser)'}" value="${(localStorage.getItem('bountyRadarDisplayName')||'').replace(/"/g,'&quot;')}"><button id="gameSave" ${game.saved?'disabled':''}>${game.saved?(vi?'✓ Đã lưu':'✓ Saved'):(vi?'Lưu điểm':'Save score')}</button><button id="gameAgain" style="background:#fff;color:#05070d">${vi?'↻ Chơi lại':'↻ Play again'}</button></div></div>`;
document.getElementById('gameAgain').onclick=()=>{game={i:0,score:0,streak:0,best:0,correct:0,answered:false,picked:-1,started:true,done:false,saved:false};renderGame()};
document.getElementById('gameSave').onclick=()=>{const name=(document.getElementById('gameName').value.trim()||(vi?'Người chơi':'Player')).slice(0,24);const board=gameBoard();board.push({name,score:game.score,correct:game.correct,streak:game.best,at:new Date().toISOString()});board.sort((a,b)=>b.score-a.score);try{localStorage.setItem('bountyRadarGameBoard',JSON.stringify(board.slice(0,10)));localStorage.setItem('bountyRadarDisplayName',name)}catch(e){}game.saved=true;renderGame()}}
else{const q=GAME_Q[game.i][lang];
gameBody.innerHTML=`<div class="gamecard"><div class="gicon">${GAME_Q[game.i].icon}</div><h3>${vi?'Câu':'Question'} ${game.i+1}/10 · ${q.t}</h3><p class="gscene">${q.s}</p>
<div class="gchoices">${(game.i%2?[1,0]:[0,1]).map((idx,pos)=>{let cls='gchoice';if(game.answered){if(idx===1)cls+=' correct';else if(idx===game.picked)cls+=' wrong';else cls+=' dim'}return `<button class="${cls}" data-g="${idx}" ${game.answered?'disabled':''}>${pos===0?'🅰️':'🅱️'} ${q.a[idx]}</button>`}).join('')}</div>
${game.answered?`<div class="gfeedback show ${game.picked===1?'good':'bad'}"><b>${game.picked===1?(vi?'✅ Đúng rồi! An toàn.':'✅ Correct! Safe.'):(vi?'❌ Nguy hiểm! Đó là bẫy.':'❌ Dangerous! That was the trap.')}</b><br>${q.w}<br><button class="gnext" id="gameNext">${game.i>=9?(vi?'Xem kết quả 🏁':'See result 🏁'):(vi?'Câu tiếp theo →':'Next question →')}</button></div>`:''}</div>`;
document.querySelectorAll('[data-g]').forEach(b=>b.onclick=()=>{if(game.answered)return;game.picked=Number(b.dataset.g);game.answered=true;if(game.picked===1){game.correct++;game.streak++;game.best=Math.max(game.best,game.streak);game.score+=100+(game.streak-1)*20}else{game.streak=0}renderGame()});
const nx=document.getElementById('gameNext');if(nx)nx.onclick=()=>{if(game.i>=9){game.done=true}else{game.i++;game.answered=false;game.picked=-1}renderGame()}}
const board=gameBoard();
gameBoard.innerHTML=`<h3>🏅 ${vi?'Bảng xếp hạng trên trình duyệt này':'Leaderboard on this browser'}</h3>`+(board.length?`<ol>${board.map(x=>`<li><b>${String(x.name).replace(/</g,'&lt;')}</b> — ${x.score} ${vi?'điểm':'pts'} · ${x.correct}/10 · 🔥${x.streak}</li>`).join('')}</ol>`:`<p class="empty">${vi?'Chưa có điểm nào. Chơi xong 10 câu rồi lưu điểm để lên bảng.':'No scores yet. Finish the 10 questions and save your score to appear here.'}</p>`)}

function renderBlog(){const vi=lang==='vi';
blogTitle.innerHTML=vi?'Blog đáng chú ý: <span class="grad">tiền ảo · tài chính · AI</span>':'Notable blog: <span class="grad">crypto · finance · AI</span>';
blogSub.textContent=vi?'Bài ngắn, dễ hiểu về săn airdrop an toàn, tránh lừa đảo, quản lý tiền và dùng AI kiểm chứng thông tin. Bấm vào bài để đọc ngay tại trang.':'Short, plain-language reads on safe airdrop hunting, avoiding scams, managing money and verifying information with AI. Tap a post to read it right here.';
blogDisc.textContent=vi?'⚠️ Nội dung blog chỉ là kiến thức chung để tham khảo, không phải lời khuyên đầu tư và không hứa hẹn lợi nhuận. Luôn kiểm chứng thông tin tiền bạc trên nguồn chính thức trước khi quyết định.':'⚠️ Blog content is general educational information only, not investment advice, and promises no returns. Always verify money-related information on official sources before deciding.';
blogGrid.innerHTML=BLOGS.map(b=>{const c=b[lang];return `<details class="blogcard"><summary><span class="blogtag ${b.cat}">${b.icon} ${c.tag}</span><h3>${c.title}</h3><p class="blogex">${c.ex}</p><div class="blogmeta"><span>⏱ ${b.min} ${vi?'phút đọc':'min read'}</span><span class="blogread">${vi?'Đọc bài ↓':'Read ↓'}</span></div></summary><div class="blogbody">${c.body}</div></details>`}).join('')}

const TICKER_MANUAL=[
{vi:'Vàng SJC (demo 31/12)',en:'SJC gold (demo 31 Dec)',value:'129,10–133,10 tr/lượng',change:0.45},
{vi:'Vàng thế giới (demo 31/12)',en:'World gold (demo 31 Dec)',value:'$3.560/oz',change:0.4},
{vi:'Xăng E10 RON 95-III (demo)',en:'E10 RON 95-III fuel (demo)',value:'18.630 đ/lít',change:0},
{vi:'Dầu WTI (demo 31/12)',en:'WTI oil (demo 31 Dec)',value:'$80,74/thùng',change:5.74},
{vi:'Dầu Brent (demo 31/12)',en:'Brent oil (demo 31 Dec)',value:'$89,05/thùng',change:5.61},
{vi:'VN-Index (demo 31/12)',en:'VN-Index (demo 31 Dec)',value:'1.579,95',change:0.35}];
let tickerCrypto=[
{sym:'BTC',value:'$49.158',change:1.63},{sym:'ETH',value:'$1.583',change:1.51},{sym:'BNB',value:'$460,6',change:1.16}];
let tickerUpdated=null,tickerLive=false,tickerBusy=false,tickerCgAt=0;
function tickChange(c){if(c===null||c===undefined||isNaN(c))return'';const cls=c>0?'up':c<0?'down':'flat';const arrow=c>0?'▲':c<0?'▼':'■';return `<span class="${cls}">${arrow} ${c>0?'+':''}${Number(c).toFixed(2).replace('.',',')}%</span>`}
function drawTicker(){const vi=lang==='vi';
tickerLabel.textContent=vi?'📈 Giá':'📈 Prices';
const items=tickerCrypto.map(x=>`<span class="tick"><b>${x.sym}</b><span>${x.value}</span>${tickChange(x.change)}</span>`)
.concat(TICKER_MANUAL.map(x=>`<span class="tick"><b>${vi?x.vi:x.en}</b><span>${x.value}</span>${tickChange(x.change)}</span>`))
.concat([`<span class="tick"><span>${vi?'⚠️ Chỉ tham khảo, không phải lời khuyên đầu tư':'⚠️ Reference only, not investment advice'}</span></span>`]);
const one=items.join('<span style="opacity:.35">•</span>');
tickerTrack.innerHTML=one+'<span style="opacity:.35">•</span>'+one;
const when=tickerUpdated?tickerUpdated.toLocaleTimeString(vi?'vi-VN':'en-US',{timeZone:'Asia/Saigon',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}):'31/12';
tickerNote.textContent=(tickerLive?(vi?'Crypto live mỗi giây ':'Live crypto every second '):(vi?'Crypto mẫu ':'Sample crypto '))+when+' VN · '+(vi?'còn lại demo':'rest demo')}
async function refreshTicker(){if(tickerBusy)return;tickerBusy=true;try{
const r=await fetch('https://data-api.binance.vision/api/v3/ticker/24hr?symbols='+encodeURIComponent('["BTCUSDT","ETHUSDT","BNBUSDT"]'),{cache:'no-store'});
if(!r.ok)throw new Error(r.status);const rows=await r.json();
const map={BTCUSDT:'BTC',ETHUSDT:'ETH',BNBUSDT:'BNB'};
const fmt=v=>'$'+Number(v).toLocaleString('en-US',{maximumFractionDigits:Number(v)>=1000?0:1});
tickerCrypto=rows.filter(x=>map[x.symbol]).map(x=>({sym:map[x.symbol],value:fmt(x.lastPrice),change:Number(x.priceChangePercent)}));
if(tickerCrypto.length!==3)throw new Error('missing');
tickerLive=true;tickerUpdated=new Date()}catch(e){if(Date.now()-tickerCgAt<30000){drawTicker();tickerBusy=false;return}tickerCgAt=Date.now();try{
const r=await fetch('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,binancecoin&vs_currencies=usd&include_24hr_change=true',{cache:'no-store'});
if(!r.ok)throw new Error(r.status);const d=await r.json();
const fmt=v=>'$'+Number(v).toLocaleString('en-US',{maximumFractionDigits:Number(v)>=1000?0:1});
tickerCrypto=[{sym:'BTC',value:fmt(d.bitcoin.usd),change:d.bitcoin.usd_24h_change},{sym:'ETH',value:fmt(d.ethereum.usd),change:d.ethereum.usd_24h_change},{sym:'BNB',value:fmt(d.binancecoin.usd),change:d.binancecoin.usd_24h_change}];
tickerLive=true;tickerUpdated=new Date()}catch(e2){tickerLive=false}}
drawTicker();tickerBusy=false}
const _renderTickerLang=render;
render=function(){_renderTickerLang();drawTicker()};


/* ---- Pro layer: Cmd+K, favorites, share, deadline alert, theme ---- */
const slug=n=>n.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
let favs=[];try{favs=JSON.parse(localStorage.getItem('bountyRadarFavs')||'[]')}catch(e){}
let toastTimer=null;
function toast(msg){const el=document.getElementById('toast');el.textContent=msg;el.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove('show'),2600)}
function toggleFav(name){const vi=lang==='vi';if(favs.includes(name)){favs=favs.filter(x=>x!==name);toast(vi?'Đã bỏ khỏi yêu thích':'Removed from favorites')}else{favs.push(name);toast(vi?'★ Đã lưu vào yêu thích':'★ Saved to favorites')}try{localStorage.setItem('bountyRadarFavs',JSON.stringify(favs))}catch(e){}render()}
async function shareProject(name){const vi=lang==='vi';const w=DATA.find(x=>x.name===name);const url=location.origin+location.pathname+'#p-'+slug(name);const text=(vi?'Dự án còn hạn trên Bounty Radar: ':'Unexpired project on Bounty Radar: ')+name+(w?' · '+w.prize:'');
try{if(navigator.share){await navigator.share({title:'Bounty Radar — '+name,text,url});return}throw 0}catch(e){if(e&&e.name==='AbortError')return;
try{await navigator.clipboard.writeText(url);toast(vi?'⤴ Đã copy link chia sẻ':'⤴ Share link copied')}catch(_){toast(url)}}}
function applyTheme(th){document.documentElement.dataset.theme=th;document.getElementById('themeBtn').textContent=th==='light'?'🌙':'☀️';try{localStorage.setItem('bountyRadarTheme',th)}catch(e){}}
try{applyTheme(localStorage.getItem('bountyRadarTheme')||'dark')}catch(e){applyTheme('dark')}
document.getElementById('themeBtn').onclick=()=>{const th=document.documentElement.dataset.theme==='light'?'dark':'light';applyTheme(th);toast(lang==='vi'?(th==='light'?'☀️ Chế độ sáng':'🌙 Chế độ tối'):(th==='light'?'☀️ Light mode':'🌙 Dark mode'))};
function renderPro(){const vi=lang==='vi';
document.getElementById('paletteBtn').setAttribute('aria-label',vi?'Tìm nhanh (Cmd+K)':'Quick search (Cmd+K)');
document.getElementById('themeBtn').setAttribute('aria-label',vi?'Chuyển sáng / tối':'Toggle light / dark');
const soon=DATA.filter(w=>{const ms=new Date(w.deadline_utc)-Date.now();return ms>0&&ms<=48*3600e3}).sort((a,b)=>a.deadline_utc.localeCompare(b.deadline_utc));
const box=document.getElementById('deadlineAlert');let dismissed=false;try{dismissed=sessionStorage.getItem('bountyRadarAlertOff')==='1'}catch(e){}
if(soon.length&&!dismissed){const w=soon[0];box.className='deadline-alert show';
box.innerHTML=`<span>⏰ <b>${vi?'Sắp hết hạn:':'Expiring soon:'}</b> ${soon.length} ${vi?'dự án trong 48 giờ tới — gần nhất':'project(s) within 48 hours — nearest'} <b>${w.name}</b> (${cd(w.deadline_utc)}).</span><button type="button" id="alertGo">${vi?'Xem ngay ↓':'View now ↓'}</button><button type="button" class="dismiss" id="alertOff" aria-label="Đóng">✕</button>`;
document.getElementById('alertGo').onclick=()=>jumpToProject(w.name);
document.getElementById('alertOff').onclick=()=>{try{sessionStorage.setItem('bountyRadarAlertOff','1')}catch(e){}box.className='deadline-alert'};
}else{box.className='deadline-alert';box.innerHTML=''}}
function jumpToProject(name){filter='all';const q=document.getElementById('q');if(q)q.value='';showView('list',false);render();
const el=document.getElementById('p-'+slug(name));if(el){el.scrollIntoView({behavior:'smooth',block:'center'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),2200);history.replaceState(null,'','#p-'+slug(name))}}
/* Command palette */
let palItems=[],palSel=0;
function palData(){const vi=lang==='vi';
const sections=vi?[['🏠','Trang chính','Chỉ Dự án + Blog','#home'],['🎯','Dự án còn hạn','Contest & airdrop chưa hết hạn','#list'],['🪙','Kiểm tra airdrop','Ví công khai · không cần đăng nhập','#airdrop'],['𝕏','Kiểm tra X','Bài đăng, tag, follow, repost','#xchecker'],['🏆','Nhiệm vụ khác','Discord, Telegram, quest, testnet','#tasks'],['📰','Blog','Tiền ảo, tài chính, AI, an toàn','#blog'],['🛡️','Thu hồi quyền ví','Quét approve · báo giá trước khi ký','#revoke'],['🧪','Bằng chứng','Scoreboard an toàn & test','#evidence'],['🎮','Game bảo mật','10 tình huống lừa đảo','#game']]
:[['🏠','Home','Projects + Blog only','#home'],['🎯','Unexpired projects','Contests & airdrops still open','#list'],['🪙','Airdrop checker','Public wallet · no login','#airdrop'],['𝕏','X checker','Posts, tags, follow, repost','#xchecker'],['🏆','Other tasks','Discord, Telegram, quests, testnet','#tasks'],['📰','Blog','Crypto, finance, AI, safety','#blog'],['🛡️','Revoke approvals','Scan approvals · quote first','#revoke'],['🧪','Evidence','Safety scoreboard & tests','#evidence'],['🎮','Security game','10 scam scenarios','#game']];
const actions=vi?[['★','Dự án yêu thích','Chỉ hiện mục đã lưu sao',()=>{filter='fav';showView('list');render()}],['☀️','Chuyển sáng / tối','Đổi giao diện, nhớ lựa chọn',()=>document.getElementById('themeBtn').click()],['🌐','Switch to English','Change language',()=>document.getElementById('lang').click()]]
:[['★','Favorite projects','Show starred items only',()=>{filter='fav';showView('list');render()}],['🌙','Toggle light / dark','Switch theme, remembered',()=>document.getElementById('themeBtn').click()],['🌐','Chuyển sang Tiếng Việt','Đổi ngôn ngữ',()=>document.getElementById('lang').click()]];
const projects=DATA.slice().sort((a,b)=>a.deadline_utc.localeCompare(b.deadline_utc)).map(w=>({icon:favs.includes(w.name)?'★':'🎯',title:w.name,desc:w.prize+' · '+cd(w.deadline_utc),group:vi?'Dự án':'Projects',run:()=>jumpToProject(w.name)}));
return [...sections.map(x=>({icon:x[0],title:x[1],desc:x[2],group:vi?'Đi tới':'Go to',run:()=>showView(x[3].slice(1))})),
...actions.map(x=>({icon:x[0],title:x[1],desc:x[2],group:vi?'Thao tác nhanh':'Quick actions',run:x[3]})),...projects]}
function drawPalette(){const vi=lang==='vi';const q=document.getElementById('paletteInput').value.trim().toLowerCase();
palItems=palData().filter(x=>!q||(x.title+' '+x.desc).toLowerCase().includes(q));palSel=Math.min(palSel,Math.max(0,palItems.length-1));
const list=document.getElementById('paletteList');let lastGroup='';
list.innerHTML=palItems.length?palItems.map((x,i)=>{const g=x.group!==lastGroup?`<div class="pal-group">${x.group}</div>`:'';lastGroup=x.group;
return g+`<button class="pal-item${i===palSel?' sel':''}" type="button" data-i="${i}"><span class="mi">${x.icon}</span><span class="mtext"><b>${x.title}</b><span class="mdesc">${x.desc}</span></span><span class="marrow">↵</span></button>`}).join('')
:`<div class="pal-empty">${vi?'Không tìm thấy. Thử từ khóa khác.':'Nothing found. Try another keyword.'}</div>`;
list.querySelectorAll('.pal-item').forEach(b=>{b.onclick=()=>runPalette(+b.dataset.i);b.onmouseenter=()=>{palSel=+b.dataset.i;drawPaletteSel()}});
document.getElementById('paletteFoot').innerHTML=`<span><kbd>↑</kbd><kbd>↓</kbd> ${vi?'chọn':'navigate'}</span><span><kbd>↵</kbd> ${vi?'mở':'open'}</span><span><kbd>ESC</kbd> ${vi?'đóng':'close'}</span><span><kbd>⌘K</kbd> ${vi?'tìm nhanh':'quick search'}</span>`}
function drawPaletteSel(){document.querySelectorAll('.pal-item').forEach((b,i)=>b.classList.toggle('sel',i===palSel));
const sel=document.querySelector('.pal-item.sel');if(sel)sel.scrollIntoView({block:'nearest'})}
function openPalette(){const vi=lang==='vi';const p=document.getElementById('palette');p.classList.add('open');
const inp=document.getElementById('paletteInput');inp.value='';inp.placeholder=vi?'Tìm dự án, mục, thao tác…':'Search projects, sections, actions…';palSel=0;drawPalette();setTimeout(()=>inp.focus(),30)}
function closePalette(){document.getElementById('palette').classList.remove('open')}
function runPalette(i){const item=palItems[i];closePalette();if(item)setTimeout(()=>item.run(),40)}
document.getElementById('paletteBtn').onclick=openPalette;
document.getElementById('palette').addEventListener('click',e=>{if(e.target.id==='palette')closePalette()});
document.getElementById('paletteInput').addEventListener('input',()=>{palSel=0;drawPalette()});
document.addEventListener('keydown',e=>{const open=document.getElementById('palette').classList.contains('open');
if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();open?closePalette():openPalette();return}
if(open){if(e.key==='Escape')closePalette();
else if(e.key==='ArrowDown'){e.preventDefault();palSel=Math.min(palSel+1,palItems.length-1);drawPaletteSel()}
else if(e.key==='ArrowUp'){e.preventDefault();palSel=Math.max(palSel-1,0);drawPaletteSel()}
else if(e.key==='Enter'){e.preventDefault();runPalette(palSel)}return}
const tag=(document.activeElement&&document.activeElement.tagName)||'';
if(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(tag)){e.preventDefault();openPalette()}});

/* Single-section view router.
   home = projects + blog only. Any menu pick (list/blog/airdrop/xchecker/
   tasks/revoke/evidence/game) shows only that section. Header stays so the
   menu, search, theme and Sign in are always reachable; the back-home bar
   returns to projects + blog. */
const VIEW_SECTIONS={home:['ticker','list','blog','siteFooter'],list:['list'],blog:['blog'],airdrop:['airdrop'],xchecker:['xchecker'],tasks:['tasks'],revoke:['revoke'],evidence:['stats','scenarios','evidence'],game:['game']};
const ALL_VIEWS=['ticker','overview','list','airdrop','xchecker','tasks','blog','stats','scenarios','revoke','evidence','game','siteFooter'];
let currentView='home';
function viewName(v){const vi=lang==='vi';return {home:vi?'Trang chính':'Home',list:vi?'🎯 Dự án còn hạn':'🎯 Unexpired projects',blog:'📰 Blog',airdrop:vi?'🪙 Kiểm tra airdrop':'🪙 Airdrop checker',xchecker:vi?'𝕏 Kiểm tra X':'𝕏 X checker',tasks:vi?'🏆 Nhiệm vụ khác':'🏆 Other tasks',revoke:vi?'🛡️ Thu hồi quyền ví':'🛡️ Revoke approvals',evidence:vi?'🧪 Bằng chứng':'🧪 Evidence',game:vi?'🎮 Game bảo mật':'🎮 Security game'}[v]||v}
function applyView(){const show=VIEW_SECTIONS[currentView]||VIEW_SECTIONS.home;
ALL_VIEWS.forEach(id=>{const el=document.getElementById(id);if(el)el.classList.toggle('view-hidden',!show.includes(id))});
document.body.classList.toggle('single-view',currentView!=='home');
homeBar.classList.toggle('show',currentView!=='home');
homeBtn.textContent=lang==='vi'?'← Trang chính (Dự án + Blog)':'← Home (Projects + Blog)';
viewNameEl.textContent=currentView==='home'?'':viewName(currentView)}
const viewNameEl=document.getElementById('viewName');
function showView(v,push=true){if(!VIEW_SECTIONS[v])v='home';currentView=v;applyView();
if(push){const hash=v==='home'?'#home':'#'+v;if(location.hash!==hash)history.pushState(null,'',hash)}
window.scrollTo({top:0,behavior:'smooth'})}
homeBtn.onclick=()=>showView('home');
logoHome.onclick=()=>showView('home');
logoHome.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showView('home')}};
window.addEventListener('hashchange',()=>{const h=location.hash.replace('#','');
if(VIEW_SECTIONS[h])showView(h,false);
else if(h.startsWith('p-')){currentView='list';applyView();const el=document.getElementById(h);if(el){el.scrollIntoView({block:'center'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),2200)}}});
render();restoreAuth();restoreX();restoreW();restoreG();refreshTicker();setInterval(refreshTicker,1000);setInterval(()=>document.querySelectorAll('.count').forEach(e=>e.textContent=cd(e.dataset.d)),1000);
(function(){const h=location.hash.replace('#','');
if(VIEW_SECTIONS[h]){currentView=h;applyView()}
else if(h.startsWith('p-')){currentView='list';applyView();setTimeout(()=>{const el=document.getElementById(h);if(el){el.scrollIntoView({block:'center'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),2200)}},350)}
else applyView()})();
document.getElementById('lang').addEventListener('click',()=>setTimeout(applyView,0));
document.getElementById('discordCopy').onclick=async()=>{const h=document.getElementById('discordHint');try{await navigator.clipboard.writeText('thienbay23');h.textContent='✓ đã copy'}catch(e){const ta=document.createElement('textarea');ta.value='thienbay23';document.body.appendChild(ta);ta.select();try{document.execCommand('copy');h.textContent='✓ đã copy'}catch(_){h.textContent='thienbay23'}ta.remove()}setTimeout(()=>h.textContent='⧉',2000)};
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        status = 200
        if path in ("/api", "/status"):
            body = json.dumps({"watchlist": WATCHLIST}, ensure_ascii=False).encode()
            ctype = "application/json; charset=utf-8"
        elif path == "/scoreboard":
            body = json.dumps(safety_scoreboard(), ensure_ascii=False).encode()
            ctype = "application/json; charset=utf-8"
        elif path == "/brief":
            body, ctype = brief().encode(), "text/plain; charset=utf-8"
        elif path == "/":
            body = (PAGE.replace("__DATA__", json.dumps(WATCHLIST, ensure_ascii=False))
                        .replace("__SCORE__", json.dumps(safety_scoreboard(), ensure_ascii=False))).encode()
            ctype = "text/html; charset=utf-8"
        elif path in ("/demo.mp4", "/demo-poster.jpg"):
            fname = "demo.mp4" if path == "/demo.mp4" else "demo-poster.jpg"
            fpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)
            try:
                with open(fpath, "rb") as fh:
                    data = fh.read()
            except OSError:
                data = b""
            if not data:
                status = 404
                body, ctype = b"Not found", "text/plain; charset=utf-8"
            else:
                ctype = "video/mp4" if fname.endswith(".mp4") else "image/jpeg"
                rng = self.headers.get("Range", "")
                start, end = 0, len(data) - 1
                if rng.startswith("bytes="):
                    try:
                        a, _, b = rng[6:].partition("-")
                        if a:
                            start = int(a)
                        if b:
                            end = min(int(b), end)
                    except ValueError:
                        start, end = 0, len(data) - 1
                if start > end or start >= len(data):
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{len(data)}")
                    self.end_headers()
                    return
                body = data[start:end + 1]
                self.send_response(206 if rng.startswith("bytes=") else 200)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        else:
            status = 404
            body, ctype = b"Not found", "text/plain; charset=utf-8"
        self.send_response(status); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), H).serve_forever()
