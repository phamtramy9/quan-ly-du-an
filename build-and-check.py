#!/usr/bin/env python3
"""
build-and-check.py — kiểm tra projects.json rồi (tuỳ chọn) nhúng vào index.html

Cách dùng (chạy trong thư mục chứa 2 file):
    python3 build-and-check.py            # chỉ kiểm tra, in lỗi nếu có
    python3 build-and-check.py --build    # kiểm tra + ghi dữ liệu vào index.html

Mã thoát: 0 = hợp lệ, 1 = có lỗi dữ liệu, 2 = lỗi file.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
JSON_PATH = HERE / "projects.json"
HTML_PATH = HERE / "index.html"

STATUS_KEYS = {"done", "run", "wait", "pause"}
TASK_TYPES = {"Lỗi", "Rủi ro", "Cần quyết định", "Nhắc hạn"}
AGENT_STATES = {"on", "sug"}
REQUIRED_PROJECT = ["id", "name", "short", "goal", "phase", "status", "statusKey",
                    "owner", "priority", "updated", "tools"]


def load():
    if not JSON_PATH.exists():
        print(f"KHÔNG THẤY file: {JSON_PATH}", file=sys.stderr)
        sys.exit(2)
    try:
        return json.loads(JSON_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"JSON KHÔNG HỢP LỆ — dòng {e.lineno}, cột {e.colno}: {e.msg}", file=sys.stderr)
        sys.exit(2)


def check(d):
    errs, warns = [], []
    projects = d.get("projects")
    if not isinstance(projects, list) or not projects:
        errs.append("projects: phải là mảng và có ít nhất 1 dự án")
        projects = []

    ids = set()
    for i, p in enumerate(projects):
        tag = p.get("id") or f"dự án #{i + 1}"
        for k in REQUIRED_PROJECT:
            if not p.get(k):
                errs.append(f"{tag}: thiếu trường '{k}'")
        if p.get("id"):
            if p["id"] in ids:
                errs.append(f"{tag}: id bị trùng")
            ids.add(p["id"])
        if p.get("statusKey") not in STATUS_KEYS:
            errs.append(f"{tag}: statusKey phải thuộc {sorted(STATUS_KEYS)}")
        prog = p.get("progress")
        if not isinstance(prog, (int, float)) or not (0 <= prog <= 100):
            errs.append(f"{tag}: progress phải là số 0–100")
        if not isinstance(p.get("tools"), list) or not p["tools"]:
            errs.append(f"{tag}: tools phải là mảng có ít nhất 1 mục")
        agents = p.get("agents")
        if not isinstance(agents, list):
            errs.append(f"{tag}: agents phải là mảng (có thể rỗng)")
        else:
            for a in agents:
                if not a.get("name") or not a.get("desc"):
                    errs.append(f"{tag}: agent thiếu name/desc")
                if a.get("state") not in AGENT_STATES:
                    errs.append(f"{tag}: agent '{a.get('name', '?')}' state phải là on/sug")
        for k in ("started", "due"):
            if k not in p:
                warns.append(f"{tag}: thiếu '{k}' (dùng \"—\" nếu chưa có)")

    for i, t in enumerate(d.get("tasks") or []):
        tag = f"việc #{i + 1}"
        if t.get("p") not in ids:
            errs.append(f"{tag}: p='{t.get('p')}' không khớp dự án nào ({sorted(ids)})")
        if t.get("type") not in TASK_TYPES:
            errs.append(f"{tag}: type phải thuộc {sorted(TASK_TYPES)}")
        for k in ("title", "detail"):
            if not t.get(k):
                errs.append(f"{tag}: thiếu {k}")

    for i, c in enumerate(d.get("changelog") or []):
        if not c.get("date") or not c.get("text"):
            errs.append(f"changelog #{i + 1}: thiếu date/text")
        if c.get("p") and c["p"] != "all" and c["p"] not in ids:
            warns.append(f"changelog #{i + 1}: p='{c.get('p')}' không khớp dự án nào")

    if not d.get("syncedAt"):
        warns.append("syncedAt: nên có, ví dụ \"21/12/2026\"")
    return errs, warns


def inject(d):
    if not HTML_PATH.exists():
        print(f"KHÔNG THẤY file: {HTML_PATH}", file=sys.stderr)
        sys.exit(2)
    html = HTML_PATH.read_text(encoding="utf-8")
    payload = json.dumps(d, ensure_ascii=False, indent=2)
    payload = payload.replace("</script", "<\\/script")
    pattern = re.compile(
        r'(<script type="application/json" id="hub-data">).*?(</script>)',
        re.S,
    )
    if not pattern.search(html):
        print("KHÔNG THẤY khối <script id=\"hub-data\"> trong index.html", file=sys.stderr)
        sys.exit(2)
    html = pattern.sub(lambda m: m.group(1) + "\n" + payload + "\n" + m.group(2), html, count=1)
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Đã nhúng dữ liệu vào {HTML_PATH.name} ({len(payload)} ký tự JSON)")


def summary(d):
    ps = d.get("projects") or []
    print(f"\n{d.get('syncedAt', '—')} · {len(ps)} dự án · {len(d.get('tasks') or [])} việc cần chú ý")
    for p in ps:
        print(f"  - {p.get('short', '?'):<20} {p.get('status', '?'):<12} {p.get('progress', '?')}%  "
              f"tools: {', '.join(p.get('tools') or [])}")
    if d.get("tasks"):
        print("  việc:")
        for t in d["tasks"]:
            print(f"    · [{t.get('type')}] {t.get('title')} ({t.get('p')}, hạn {t.get('due', '—')})")


def main():
    data = load()
    errs, warns = check(data)
    for w in warns:
        print(f"CẢNH BÁO: {w}")
    if errs:
        print(f"\n{len(errs)} LỖI — chưa ghi gì vào HTML:", file=sys.stderr)
        for e in errs:
            print(f"  ✗ {e}", file=sys.stderr)
        sys.exit(1)
    print("Dữ liệu hợp lệ.")
    summary(data)
    if "--build" in sys.argv:
        inject(data)
    else:
        print("\n(chưa ghi vào HTML — thêm --build để cập nhật trang)")


if __name__ == "__main__":
    main()
