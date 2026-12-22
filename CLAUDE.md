Hướng dẫn cho Claude — Quản lý dự án của Trà My

Thư mục này là một web quản lý 3 dự án, không cần server. Đọc hết file này trước khi sửa bất cứ thứ gì.

1. Các file
File	Vai trò	Có được sửa?
projects.json	Nguồn dữ liệu duy nhất (dự án, việc cần chú ý, lịch sử)	✅ sửa trực tiếp
index.html	Giao diện web + bản dữ liệu nhúng để mở offline	❌ không sửa tay
build-and-check.py	Kiểm tra dữ liệu rồi nhúng vào HTML	❌ trừ khi được yêu cầu
CLAUDE.md	File này	—

Quy tắc vàng: chỉ sửa projects.json, rồi chạy

python3 build-and-check.py --build

Lệnh này kiểm tra schema, báo lỗi nếu có, và ghi dữ liệu vào index.html. Nếu bỏ --build thì chỉ kiểm tra, không ghi. Khi trang đã đặt trên GitHub Pages thì chỉ cần commit projects.json, không cần build lại.

2. Cấu trúc projects.json
json
{
  "syncedAt": "21/12/2026",
  "notion": { "projects": "url", "tasks": "url", "hub": "url" },
  "projects": [ { ... } ],
  "tasks":    [ { ... } ],
  "changelog":[ { ... } ]
}
2.1 projects[] — mỗi phần tử là 1 dự án
Trường	Kiểu	Ghi chú
id	string	bot · tax · mkt. Không đổi id đã có (task và changelog tham chiếu tới nó)
name	string	Tên đầy đủ, hiện ở đầu trang chi tiết
short	string	≤ 22 ký tự, hiện trên tab
tone	string	Màu chủ đạo: #3ecf8e xanh lá · #5aa9ff xanh dương · #ff7a45 cam · #ffc857 vàng · #b58cff tím
status	string	Chữ hiển thị, ví dụ Đang chạy, Hoàn thành, Tạm dừng
statusKey	string	Bắt buộc một trong done run wait pause — quyết định màu nhãn
progress	number	0–100, số nguyên
goal	string	1–2 câu, mục tiêu cuối cùng
phase	string	Đang ở giai đoạn nào, cụ thể
tools	string[]	Ít nhất 1 mục, ví dụ ["Claude","n8n","Meta","Lark Base"]
owner	string	Ai dùng / ai chịu ảnh hưởng
priority	string	Cao · Trung bình · Thấp
started, due	string	dd/mm/yyyy hoặc "—" nếu chưa có
updated	string	Ngày cập nhật gần nhất dd/mm/yyyy
warning	string	Chuỗi rỗng "" = không có cảnh báo. Nếu có thì viết 1 câu nêu rõ rủi ro + hậu quả
notes	string	Ghi chú tự do, quyết định đã chốt, lý do thay đổi
agents	array	[{ "name": "...", "state": "on"|"sug", "desc": "..." }] — on = đang chạy, sug = gợi ý
links	object	Tuỳ chọn. Liên kết tắt tới nơi xử lý của dự án, dạng { "Nhãn hiển thị": "https://..." }, ví dụ { "Lark Base — log tin nhắn": "https://..." }. Hiện ở panel "Liên kết nhanh" trên trang chi tiết. Bỏ trống/không có field cũng được — chỉ thêm URL mình chắc chắn đúng, không đoán
2.2 tasks[] — bảng "Cảnh báo & việc cần chú ý"
Trường	Ghi chú
p	id dự án, phải khớp projects[].id
type	Bắt buộc: Lỗi (đỏ) · Rủi ro (vàng) · Cần quyết định (tím) · Nhắc hạn (xanh)
level	Cao · Trung bình · Thấp
title	Việc cần làm, bắt đầu bằng động từ
detail	Cụ thể: hiện tượng + cách xử lý hoặc ngưỡng
due	dd/mm/yyyy hoặc "—"
2.3 changelog[] — lịch sử, mới nhất ở trên

{ "date": "dd/mm/yyyy", "p": "bot" | "tax" | "mkt" | "all", "text": "một dòng" }. Giữ tối đa ~20 mục.

3. Khi được yêu cầu cập nhật
Đọc projects.json.
Sửa đúng trường liên quan. Không đổi dự án/việc không được nhắc tới.
Cập nhật updated của dự án vừa sửa và syncedAt ở gốc.
Thêm 1 dòng changelog mô tả việc vừa làm.
Chạy python3 build-and-check.py --build, phải thấy Dữ liệu hợp lệ. và Đã nhúng dữ liệu...
Commit + push (nếu đã có repo) để web cập nhật.
Báo lại ngắn: đã đổi gì, ở dự án nào.

Ví dụ câu lệnh thường gặp → hành động:

“Skill thuế đã có 5 người dùng, tiến độ 95%” → progress: 95, cập nhật phase, thêm changelog.
“Bot bị lỗi gửi tin lúc 9h” → thêm tasks type Lỗi, bổ sung warning nếu lỗi còn tiếp diễn.
“Đã xử lý xong việc X” → xoá phần tử khỏi tasks, xoá khỏi warning nếu là cảnh báo duy nhất.
“Dự án đối thủ tạm dừng” → status: "Tạm dừng", statusKey: "pause".
4. Không được làm
Không bịa số liệu, ngày, hay tiến độ khi người dùng chưa nói.
Không xoá dự án, không đổi id, không đổi thứ tự 3 dự án.
Không đưa API key, token, mật khẩu, thông tin khách hàng vào file này — repo này công khai.
Không copy lời thoại, slogan hay hình ảnh của đối thủ vào ghi chú. Chỉ ghi ý tưởng.
Không sửa trực tiếp khối <script id="hub-data"> trong index.html; lần build sau sẽ ghi đè.
5. Cách web đọc dữ liệu
Trên GitHub Pages: trang fetch("projects.json") mỗi lần mở → sửa JSON + push là web đổi ngay.
Mở file index.html trực tiếp (double-click): dùng bản dữ liệu nhúng sẵn → muốn thấy thay đổi phải chạy --build.
Fetch lỗi (mất mạng, mở sai thư mục): tự lùi về bản nhúng, trang vẫn chạy.
6. Tính năng giao diện (không cần sửa khi chỉ cập nhật số liệu)
KPI theo loại: ô "Cảnh báo mở" ở trang Tổng quan tự đếm theo 4 loại (Lỗi/Rủi ro/Cần quyết định/Nhắc hạn) từ tasks[], không cần sửa gì thêm.
Bộ lọc việc cần chú ý: nút lọc theo loại ở trang Tổng quan, lọc bằng JS phía client, không đụng tới dữ liệu.
Lịch sử cập nhật dạng timeline: vẫn đọc từ changelog[] như cũ, chỉ đổi cách hiển thị.
Nút "Sơ đồ" (trên mỗi thẻ dự án và trang chi tiết): tự dựng sơ đồ quy trình (Mermaid, tải từ CDN khi bấm) + thẻ tóm tắt, hoàn toàn từ goal/phase/tools/agents/warning/tasks đã có — không cần thêm trường riêng cho sơ đồ. Nếu muốn sơ đồ đẹp hơn/đúng hơn, chỉnh goal, phase, tools, agents là sơ đồ tự đổi theo.
7. Kiểm tra nhanh khi có sự cố
Hiện tượng	Nguyên nhân thường gặp
Trang trắng, không có tab	JSON hỏng — chạy python3 build-and-check.py xem báo gì
Banner đỏ “Dữ liệu có N lỗi”	Schema sai: thiếu trường bắt buộc, statusKey/type/state sai giá trị
Số liệu cũ	Chưa push, hoặc cache — Ctrl/Cmd + Shift + R
