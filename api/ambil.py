"""Vercel Function: POST /api/ambil — kirim ZIP materi week bila akses lolos."""

from __future__ import annotations

import base64
import json
import sys
import traceback
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from codero_server.core import ApiError, handle_ambil  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        try:
            length_raw = self.headers.get("Content-Length", "0")
            try:
                length = int(length_raw)
            except (TypeError, ValueError) as exc:
                raise ApiError(400, "Header Content-Length tidak valid.") from exc
            if length <= 0:
                raise ApiError(400, "Body permintaan kosong.")
            if length > 64 * 1024:
                raise ApiError(413, "Body permintaan terlalu besar.")

            raw = self.rfile.read(length)
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ApiError(400, "Body permintaan harus berupa JSON yang valid.") from exc
            if not isinstance(payload, dict):
                raise ApiError(400, "Body permintaan harus berupa objek JSON.")

            week_query = payload.get("week")
            if not isinstance(week_query, str) or not week_query.strip():
                raise ApiError(400, "Field 'week' wajib diisi.")
            kode = payload.get("kode")
            if kode is not None and not isinstance(kode, str):
                raise ApiError(400, "Field 'kode' harus berupa teks.")

            zip_bytes, meta = handle_ambil(week_query.strip(), code=kode)
            meta_b64 = base64.b64encode(
                json.dumps(meta, ensure_ascii=False).encode("utf-8")
            ).decode("ascii")

            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(zip_bytes)))
            self.send_header("Content-Disposition", 'attachment; filename="codero-week.zip"')
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Codero-Meta", meta_b64)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(zip_bytes)
        except ApiError as exc:
            self._send_json(exc.status, {"ok": False, "error": exc.message})
        except Exception:
            traceback.print_exc()
            self._send_json(
                500, {"ok": False, "error": "Terjadi kesalahan internal di server Codero."}
            )

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        pass
