import csv
import json
import os
import re
import threading
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

DATA = Path(os.getenv("DATA_DIR", Path.home() / "VibeCoding" / "batch5"))
FILE = DATA / "registrations.csv"
HEADER = ["報名時間", "報名編號", "姓名", "電子郵件", "部門或單位", "想做的工具"]
LOCK = threading.Lock()


def save(values=None):
    with LOCK, FILE.open("a+", encoding="utf-8-sig", newline="") as f:
        f.seek(0)
        reader = csv.reader(f)
        writer = csv.writer(f)
        header = next(reader, None)
        if header is None:
            writer.writerow(HEADER)
        elif header != HEADER:
            raise ValueError("Unexpected CSV header")
        if values:
            for row in reader:
                if len(row) != len(HEADER):
                    raise ValueError("Malformed CSV")
                if row[3].casefold() == values[1].casefold():
                    return None
            ref = "VC5-" + uuid4().hex[:12].upper()
            now = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
            f.seek(0, 2)
            writer.writerow([now, ref, *values])
            f.flush()
            os.fsync(f.fileno())
            return ref


def validate(data):
    if not isinstance(data, dict) or data.get("consent") is not True:
        raise ValueError
    fields = []
    for key, limit in (("name", 60), ("email", 254), ("team", 80), ("idea", 400)):
        value = data.get(key, "")
        if not isinstance(value, str):
            raise ValueError
        value = " ".join(value.split())
        if len(value) > limit or any(ord(c) < 32 for c in value):
            raise ValueError
        if value.startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")):
            value = "'" + value
        fields.append(value)
    if not fields[0] or not re.fullmatch(r"[^@\s,]+@[^@\s,]+\.[^@\s,]+", fields[1]):
        raise ValueError
    return fields


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def reply(self, status, data, mime="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urlsplit(self.path).path not in ("/", "/index.html"):
            return self.reply(404, {})
        self.reply(200, Path(__file__).with_name("index.html").read_bytes(), "text/html")

    def do_POST(self):
        if self.path != "/api/register":
            return self.reply(404, {})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                return self.reply(413, {})
            fields = validate(json.loads(self.rfile.read(size).decode()))
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "請確認姓名、電子郵件及同意欄位。"})
        try:
            ref = save(fields)
        except (OSError, ValueError, csv.Error):
            return self.reply(503, {"error": "資料暫時無法儲存，請稍後再試。"})
        if not ref:
            return self.reply(409, {"error": "此信箱已報名，如需修改請聯絡主辦單位。"})
        self.reply(201, {"ref": ref})


if __name__ == "__main__":
    os.umask(0o077)
    DATA.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", int(os.getenv("PORT", "8525"))), Handler)
    save()
    print("http://127.0.0.1:%s/" % server.server_port, FILE, flush=True)
    server.serve_forever()
