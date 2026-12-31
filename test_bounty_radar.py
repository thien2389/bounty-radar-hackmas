#!/usr/bin/env python3
"""Automated tests for Bounty Radar. Run: python3 -m unittest -v test_bounty_radar.py"""
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

from datetime import datetime, timezone

from agent import (
    WATCHLIST,
    active_watchlist,
    is_expired,
    brief,
    build_wallet_checklist,
    build_x_checklist,
    looks_like_secret,
    safety_scoreboard,
    validate_wallet,
    validate_x_handle,
)
from server import H

EVM = "0x" + "a" * 40
SOL = "11111111111111111111111111111111"


class ValidationTests(unittest.TestCase):
    def test_x_handle_valid(self):
        self.assertEqual(validate_x_handle("@alice_1"), "alice_1")
        self.assertEqual(validate_x_handle("bob"), "bob")

    def test_x_handle_invalid(self):
        for bad in ["", "@bad-handle!", "a" * 16, "with space", None, 123]:
            self.assertIsNone(validate_x_handle(bad))

    def test_wallet_valid(self):
        self.assertEqual(validate_wallet(EVM, "evm"), EVM)
        self.assertEqual(validate_wallet(SOL, "sol"), SOL)

    def test_wallet_invalid(self):
        self.assertIsNone(validate_wallet("0x123", "evm"))
        self.assertIsNone(validate_wallet(EVM, "sol"))
        self.assertIsNone(validate_wallet("0OIl" * 9, "sol"))
        self.assertIsNone(validate_wallet("", "evm"))

    def test_secret_guard(self):
        self.assertTrue(looks_like_secret(" ".join(["word"] * 12)))
        self.assertTrue(looks_like_secret("my seed phrase"))
        self.assertTrue(looks_like_secret("paste your api key"))
        self.assertFalse(looks_like_secret("@alice_1"))
        self.assertFalse(looks_like_secret(EVM))


class ChecklistTests(unittest.TestCase):
    def test_x_checklist_post(self):
        tasks = build_x_checklist("@alice_1", "post", "@project")
        self.assertGreaterEqual(len(tasks), 3)
        self.assertTrue(any("x.com/search" in t["url"] for t in tasks))
        self.assertTrue(all("seed" not in t["title"].lower() for t in tasks))

    def test_x_checklist_follow_and_reply(self):
        self.assertTrue(any(t["url"].endswith("/following")
                            for t in build_x_checklist("alice_1", "follow")))
        self.assertTrue(any(t["url"].endswith("/with_replies")
                            for t in build_x_checklist("alice_1", "reply")))

    def test_x_checklist_rejects_bad_handle(self):
        with self.assertRaises(ValueError):
            build_x_checklist("@bad-handle!")

    def test_wallet_checklist(self):
        tasks = build_wallet_checklist(EVM, "base")
        self.assertEqual(len(tasks), 4)
        self.assertIn("basescan.org", tasks[0]["url"])
        sol_tasks = build_wallet_checklist(SOL, "solana")
        self.assertIn("solscan.io", sol_tasks[0]["url"])

    def test_wallet_checklist_rejects_bad_address(self):
        with self.assertRaises(ValueError):
            build_wallet_checklist("not-an-address", "base")


class ScoreboardTests(unittest.TestCase):
    def test_scoreboard_all_sample_checks_pass(self):
        board = safety_scoreboard()
        self.assertEqual(board["sample_checks_passed"], board["sample_checks_run"])
        self.assertGreaterEqual(board["sample_checks_run"], 20)

    def test_scoreboard_zero_secrets(self):
        board = safety_scoreboard()
        self.assertEqual(board["seed_api_cookie_requests"], 0)
        self.assertEqual(board["keys_stored_server_side"], 0)
        self.assertEqual(board["personal_data_collected"], 0)

    def test_watchlist_and_brief(self):
        self.assertGreaterEqual(len(WATCHLIST), 10)
        self.assertTrue(all(w["name"] and w["deadline_utc"] for w in WATCHLIST))
        self.assertIn("Bounty Radar brief", brief())


class EndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), H)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as r:
            return r.status, r.headers.get_content_type(), r.read().decode("utf-8")

    def test_homepage_has_evidence_and_scoreboard(self):
        status, ctype, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "text/html")
        self.assertIn('id="evidence"', body)
        self.assertIn("renderEvidence", body)
        self.assertIn("test_bounty_radar.py", body)
        self.assertNotIn("__SCORE__", body)
        self.assertNotIn("__DATA__", body)

    def test_api(self):
        status, ctype, body = self.get("/api")
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "application/json")
        self.assertGreaterEqual(len(json.loads(body)["watchlist"]), 10)

    def test_scoreboard_endpoint(self):
        status, _, body = self.get("/scoreboard")
        self.assertEqual(status, 200)
        board = json.loads(body)
        self.assertEqual(board["sample_checks_passed"], board["sample_checks_run"])
        self.assertEqual(board["seed_api_cookie_requests"], 0)

    def test_brief(self):
        status, ctype, body = self.get("/brief")
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "text/plain")
        self.assertIn("Bounty Radar brief", body)

    def test_only_unexpired_featured(self):
        now = datetime(2027, 1, 1, 2, 43, tzinfo=timezone.utc)
        active = active_watchlist(now)
        self.assertTrue(active)
        self.assertTrue(all(not is_expired(w, now) for w in active))
        self.assertTrue(is_expired({"deadline_utc": "2026-12-31T00:00:00Z"}, now))
        status, _, body = self.get("/")
        self.assertIn("filter='active'", body)
        self.assertIn("Còn hạn", body)

    def test_security_game_in_page_no_external_links(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn('id="game"', body)
        self.assertIn("GAME_Q", body)
        self.assertIn("renderGame", body)
        self.assertIn("bountyRadarGameBoard", body)
        game_js = body[body.index("GAME_Q"):body.index("function renderBlog")]
        self.assertNotIn("http://", game_js)
        self.assertNotIn("https://", game_js)
        self.assertEqual(game_js.count("icon:'"), 10)


    def test_wallet_revoke_section(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn('id="revoke"', body)
        self.assertIn("window.ethereum", body)
        self.assertIn("eth_requestAccounts", body)
        self.assertIn("0x095ea7b3", body)  # approve(spender, 0)
        self.assertIn("REV_SERVICE_EVM", body)
        self.assertIn("REV_SERVICE_SOL", body)
        self.assertIn("solana", body)
        for net in ["ethereum", "base", "bsc", "arbitrum", "optimism",
                    "polygon", "avalanche", "linea", "zksync", "scroll",
                    "mantle", "fantom", "celo", "gnosis"]:
            self.assertIn(net + ":{type:'evm'", body)
        self.assertIn("$1", body)
        self.assertIn("revConfirm", body)

    def test_toc_header_auth_main_order_game_last(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        for marker in ['id="menuBtn"', 'id="menuPanel"', 'id="tocGrid"',
                       'id="signInBtn"', 'id="registerBtn"', 'id="authModal"',
                       "Sign in", "Đăng ký"]:
            self.assertIn(marker, body)
        for href in ["#list", "#airdrop", "#xchecker", "#tasks",
                     "#blog", "#revoke", "#evidence", "#game"]:
            self.assertIn("'" + href + "'", body)
        order = ['id="list"', 'id="airdrop"', 'id="xchecker"',
                 'id="tasks"', 'id="blog"', 'id="revoke"',
                 'id="evidence"', 'id="game"', '<footer id="siteFooter">']
        positions = [body.index(x) for x in order]
        self.assertEqual(positions, sorted(positions))
        # Header auth is compact at the top; the form itself is a modal,
        # not a big block inside the checker section.
        self.assertLess(body.index('id="signInBtn"'), body.index('id="list"'))
        self.assertGreater(body.index('id="authModal"'), body.index('id="game"'))


    def test_hamburger_menu_gathers_topics_at_top(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        # ☰ button in the sticky header, before Sign in and the hero
        self.assertIn("☰", body)
        self.assertIn('aria-controls="menuPanel"', body)
        self.assertIn('aria-expanded="false"', body)
        self.assertLess(body.index('id="menuBtn"'), body.index('id="signInBtn"'))
        self.assertLess(body.index('id="menuPanel"'), body.index('id="overview"'))
        # Topics live in the menu; choosing one closes it; Esc/outside too
        self.assertIn("menu-item", body)
        self.assertIn("closeMenu", body)
        self.assertIn("toggleMenu", body)
        self.assertIn("Escape", body)
        for href in ["#list", "#airdrop", "#xchecker", "#tasks",
                     "#blog", "#revoke", "#evidence", "#game"]:
            self.assertIn("'" + href + "'", body)
        # Premium floating dropdown (Linear/Vercel/Raycast style):
        # absolute panel, grouped topics, icon tiles, quiet hover arrow,
        # no noisy badges/dividers pushing the header around.
        self.assertIn(".menu-panel{position:absolute", body)
        self.assertIn("backdrop-filter:blur(20px)", body)
        self.assertIn(".menu-group{", body)
        self.assertIn("menu-group", body)
        self.assertIn("Trang chính", body)
        self.assertIn(".menu-item .mi{flex:none;width:34px;height:34px", body)
        self.assertIn(".menu-item:hover .marrow", body)
        self.assertIn('class="marrow"', body)
        self.assertNotIn("tocbadge", body.split("const menuItem")[1].split("tocGrid.innerHTML")[0])
        # No big standalone TOC card section left in the page body
        self.assertNotIn('class="toc"', body)
        self.assertNotIn('id="toc"', body)
        # Full-bleed one-row mobile header: no short floating frame,
        # logo on one line, auth buttons never wrap to a second row.
        self.assertIn("nav.topbar{margin:0 -20px;padding:10px 20px;flex-wrap:nowrap}", body)
        self.assertIn("nav.topbar{margin:0 -12px;padding:8px 12px;gap:6px;align-items:center}", body)
        self.assertIn(".logo{white-space:nowrap}", body)
        self.assertIn(".head-actions{flex-wrap:nowrap;flex:none}", body)

    def test_pro_layer_cmdk_favorites_share_alert_theme(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        # Cmd+K command palette + header buttons
        for marker in ['id="palette"', 'id="paletteInput"', 'id="paletteBtn"',
                       'id="themeBtn"', 'id="deadlineAlert"', 'id="toast"',
                       "openPalette", "drawPalette", "palData",
                       "metaKey", "ctrlKey", "ArrowDown", "ArrowUp"]:
            self.assertIn(marker, body)
        self.assertLess(body.index('id="paletteBtn"'), body.index('id="signInBtn"'))
        # Favorites (localStorage) + share link + deadline alert + theme
        for marker in ["bountyRadarFavs", "toggleFav", "shareProject",
                       "navigator.share", "deadline-alert", "renderPro",
                       "bountyRadarTheme", 'data-theme="light"',
                       "applyTheme", "jumpToProject", "filter==='fav'"]:
            self.assertIn(marker, body)
        self.assertIn("★ Yêu thích", body)
        self.assertIn("27/27", body)

    def test_metamask_blog_public_vs_private_key(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        for marker in ["Địa chỉ ví công khai (public address)",
                       "0x1234…abcd", "không phải ví thật",
                       "Private key (khóa riêng tư",
                       "không phải “địa chỉ riêng tư”",
                       "64 ký tự hex", "0x••••••••••••",
                       "từ-1 từ-2 … từ-12", "không phải seed thật",
                       "Public wallet address", "not a real wallet",
                       "Private key (not a “private address”)",
                       "word-1 word-2 … word-12", "not a real seed"]:
            self.assertIn(marker, body)

    def test_single_section_views_home_projects_blog_only(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        # Home = ticker chrome + projects + blog + footer; no checker,
        # revoke, evidence, game, hero or stats sections on the main page.
        self.assertIn("home:['ticker','list','blog','siteFooter']", body)
        # Every menu pick shows only that one section.
        for view in ["list:['list']", "blog:['blog']",
                     "airdrop:['airdrop']", "xchecker:['xchecker']",
                     "tasks:['tasks']", "revoke:['revoke']",
                     "game:['game']"]:
            self.assertIn(view, body)
        self.assertIn("evidence:['stats','scenarios','evidence']", body)
        for marker in ['id="homeBar"', 'id="homeBtn"', 'id="viewName"',
                       'id="logoHome"', "showView", "applyView",
                       "VIEW_SECTIONS", "view-hidden",
                       "Trang chính (Dự án + Blog)", "'#home'",
                       "chỉ hiện đúng mục đó"]:
            self.assertIn(marker, body)
        # Checkers are sibling sections now, not nested inside one wrapper,
        # so each can be shown alone; tasks keeps its own login lock.
        self.assertNotIn('id="xcheck"', body)
        self.assertIn('<section class="xcheck" id="airdrop">', body)
        self.assertIn('<section class="xcheck" id="xchecker">', body)
        self.assertIn('<section class="xcheck" id="tasks">', body)
        self.assertIn('id="tasksLocked"', body)
        self.assertIn('id="taskLockNote"', body)
        # Menu groups: home/projects/blog under Trang chính, rest under Thêm
        self.assertIn("'#airdrop',0]", body)
        self.assertIn("'#blog',1]", body)


    def test_demo_video_in_evidence_and_test_sources(self):
        _, _, body = self.get("/")
        # English demo video plays in-page inside Evidence, no external host
        self.assertIn('src="/demo.mp4"', body)
        self.assertIn('poster="/demo-poster.jpg"', body)
        self.assertIn("41-second English demo video", body)
        self.assertIn("test source pages at the end", body)
        # Test source pages linked from Evidence
        self.assertIn("/scoreboard", body)
        self.assertIn("blob/main/test_bounty_radar.py", body)
        # Video file served with range support for seeking
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/demo.mp4",
            headers={"Range": "bytes=0-99"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(r.status, 206)
            self.assertEqual(r.headers.get_content_type(), "video/mp4")
            self.assertEqual(len(r.read()), 100)
            self.assertIn("bytes 0-99/", r.headers["Content-Range"])

    def test_unknown_path_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/nope")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
