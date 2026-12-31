# Bounty Radar — Trình bày dự án (Tiếng Việt)

**Bounty Radar** là agent cá nhân chạy trên **Fly.io Sprite**, tham dự Fly.io Hack-mas. Dự án giúp người dùng tìm và kiểm tra các cuộc thi/bounty miễn phí, nhiệm vụ airdrop và quest bằng **thông tin công khai**, với giao diện song ngữ Việt/Anh.

- **Demo trực tiếp:** https://bounty-radar-cavsr.sprites.app
- **Mã nguồn:** https://github.com/thien2389/bounty-radar-hackmas
- **Video demo:** [demo.mp4](demo.mp4) (ảnh bìa: [demo-poster.jpg](demo-poster.jpg)) — video 41 giây, 1280×720, phát ngay trong mục Evidence của demo.
- **Bài đăng X:** https://x.com/thiennguyen3312/status/2138720116162662437
- **Connector:** Fly.io Machines (custom API) — khóa ở lại gateway của Sprites, không vào trong Sprite.
- **Sprite:** `bounty-radar` (1 CPU / 1 GB, idle 1 phút, giới hạn chi tiêu cứng $1, không thẻ).

## Tính năng chính

- **Trang chính gọn:** chỉ hiển thị Dự án + Blog (kèm thanh giá và footer). Chọn mục trong menu ☰ sẽ mở **một section duy nhất** (single-section views, hash-routed như `#home`, `#airdrop`, `#xchecker`), có nút quay lại trang chính.
- **Kiểm tra airdrop / ví công khai — không cần đăng nhập:** dán địa chỉ ví công khai (EVM/Solana), chọn mạng và dự án mẫu để nhận checklist, link explorer và trang kiểm tra chính thức.
- **Các checker nhiệm vụ khác:** X (handle công khai), Discord, Telegram, Galxe/Zealy/TaskOn, testnet/faucet, điểm danh hằng ngày và email waitlist — đều từ handle/link công khai, có checklist tích chọn và link xác minh công khai.
- **Đăng nhập demo:** nút Google / X / Discord / Telegram (UI demo OAuth, chưa nối OAuth thật) hoặc tài khoản demo lưu chỉ trong trình duyệt của người dùng.
- **Thu hồi phê duyệt ví (wallet approval revoke):** kết nối ví trình duyệt, quét các phê duyệt ERC-20 còn mở trên nhiều mạng EVM và Solana, báo giá **phí dịch vụ đúng $1** trước khi ký; mỗi lần thu hồi được ký riêng. Người dùng cũng có thể tự thu hồi miễn phí qua explorer.
- **Trò chơi an toàn trong trang:** “Never hand over the keys!” với 10 tình huống lừa đảo.
- **Blog:** bài giới thiệu Bounty Radar và mục blog nổi bật về crypto, tài chính cá nhân và AI — gồm hướng dẫn tạo ví MetaMask an toàn và phân biệt địa chỉ công khai với khóa riêng/seed.
- **Tiện ích:** Cmd+K/Ctrl+K command palette, ★ yêu thích, ⤴ chia sẻ từng dự án, ⏰ cảnh báo hạn chót 48 giờ, giao diện sáng/tối, thanh giá BTC/ETH/BNB trực tiếp.

## Kiểm thử & bằng chứng

- **27 test tự động** trong `test_bounty_radar.py` — chạy: `python3 -m unittest -v test_bounty_radar.py` → `Ran 27 tests ... OK`.
- **Bảng điểm an toàn (scoreboard):** kiểm tra mẫu đạt **20/20**, phục vụ tại `/scoreboard`; ngoài ra có `/api` và `/brief`.
- **Video demo** `demo.mp4` phát trong mục Evidence, kết thúc bằng kết quả test và các endpoint bằng chứng.
- Chạy cục bộ: `python3 agent.py` (bản tin) và `python3 server.py` (dashboard tại http://localhost:8080, không phụ thuộc thư viện ngoài).

## An toàn & riêng tư

- Chỉ dùng **thông tin công khai**: handle công khai và địa chỉ ví công khai.
- Ứng dụng **không bao giờ** yêu cầu mật khẩu, API key, cookie, token, **seed phrase hay private key**.
- 0 yêu cầu seed/API key/cookie, 0 khóa lưu phía máy chủ, 0 dữ liệu cá nhân thu thập (theo scoreboard).
- **Không bao giờ nhập seed phrase hoặc private key** vào bất kỳ trang nào; chỉ dùng địa chỉ công khai và không ký giao dịch lạ.

## Liên hệ

- X: [@thiennguyen3312](https://x.com/thiennguyen3312)
- Discord: `thienbay23`
- GitHub: [thien2389](https://github.com/thien2389)
