#!/usr/bin/env python3
"""Fake FlashAir card for App Store screenshots.

Serves a listing whose sizes match the bytes it sends (the app verifies them),
slowly enough to photograph a sync in progress.
"""
import io
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from PIL import Image

DIR = "/DCIM/100__TSB"
DATE = (2026 - 1980) << 9 | 12 << 5 | 20
FILES = {}
for i in range(16):
    top = (30 + i * 9, 70 + i * 6, 140 + i * 5)
    img = Image.new("RGB", (1500, 1000))
    img.paste(top, (0, 0, 1500, 600))
    img.paste((40, 60 + i * 4, 60), (0, 600, 1500, 1000))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    size = 4_600_000 + (i * 733_331) % 2_900_000
    FILES[f"IMG_{4812 + i}.JPG"] = buf.getvalue().ljust(size, b"\0")


class Card(BaseHTTPRequestHandler):
    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/command.cgi":
            d = parse_qs(url.query).get("DIR", ["/DCIM"])[0].rstrip("/")
            rows = ["WLANSD_FILELIST"]
            if d == "/DCIM":
                rows.append(f"/DCIM,100__TSB,0,16,{DATE},0")
            elif d == DIR:
                for i, (n, b) in enumerate(FILES.items()):
                    rows.append(f"{DIR},{n},{len(b)},32,{DATE},{(9 << 11) | (i << 5)}")
            return self.reply(("\r\n".join(rows) + "\r\n").encode(), "text/plain")
        body = FILES.get(url.path.rsplit("/", 1)[-1])
        if body is None:
            return self.send_error(404)
        time.sleep(1.2)
        self.reply(body, "image/jpeg")


ThreadingHTTPServer(("0.0.0.0", 80), Card).serve_forever()
