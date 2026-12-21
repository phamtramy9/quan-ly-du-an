# Quản lý dự án

Web quản lý 3 dự án cá nhân. Không backend, không build tool — chỉ HTML + JSON.

Mở: `https://<username>.github.io/quan-ly-du-an/`

## Nội dung

| File | Vai trò |
|---|---|
| `index.html` | Toàn bộ giao diện (tab, thẻ dự án, cảnh báo) |
| `projects.json` | **Dữ liệu** — sửa file này để cập nhật web |
| `CLAUDE.md` | Quy tắc cập nhật cho Claude (đọc trước khi sửa) |
| `build-and-check.py` | Kiểm tra dữ liệu + nhúng vào `index.html` |
| `.nojekyll` | Để GitHub Pages phục vụ file tĩnh bình thường |

## Cập nhật

Sửa `projects.json` rồi commit/push. Trên GitHub Pages, trang tự đọc `projects.json` mỗi lần mở — **không cần chạy build**. Bản nhúng trong `index.html` chỉ dùng khi mở file offline trên máy; muốn đồng bộ bản offline thì chạy:

```bash
python3 build-and-check.py --build
```

## Chạy thử trên máy

```bash
python3 -m http.server 8000
# mở http://localhost:8000
```
