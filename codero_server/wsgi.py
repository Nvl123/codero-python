"""Entrypoint WSGI tunggal untuk Vercel (`[tool.vercel] entrypoint`).

Menangani:
- GET  /              -> info health sederhana
- GET  /api/list      -> daftar week + challenge beserta status kunci
- POST /api/ambil     -> kirim ZIP materi week/challenge bila akses lolos
"""

from __future__ import annotations

import base64
import json
import traceback
from http import HTTPStatus
from typing import Any, Callable, Iterable

from .core import (
    ApiError,
    handle_admin_buka,
    handle_admin_tutup,
    handle_ambil,
    handle_list,
)

StartResponse = Callable[[str, list[tuple[str, str]]], Any]


def _status_line(code: int) -> str:
    try:
        phrase = HTTPStatus(code).phrase
    except ValueError:
        phrase = "OK" if 200 <= code < 300 else "Error"
    return f"{code} {phrase}"


def _json_response(
    start_response: StartResponse,
    code: int,
    payload: dict[str, Any],
    extra_headers: list[tuple[str, str]] | None = None,
) -> list[bytes]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
        ("Access-Control-Allow-Origin", "*"),
    ]
    if extra_headers:
        headers.extend(extra_headers)
    start_response(_status_line(code), headers)
    return [body]


def _error_response(start_response: StartResponse, code: int, message: str) -> list[bytes]:
    return _json_response(start_response, code, {"ok": False, "error": message})


def _read_json_body(environ: dict[str, Any]) -> dict[str, Any]:
    raw_length = str(environ.get("CONTENT_LENGTH", "") or "0").strip()
    try:
        length = int(raw_length)
    except ValueError as exc:
        raise ApiError(400, "Header Content-Length tidak valid.") from exc
    if length <= 0:
        raise ApiError(400, "Body permintaan kosong.")
    if length > 64 * 1024:
        raise ApiError(413, "Body permintaan terlalu besar.")

    stream = environ.get("wsgi.input")
    if stream is None:
        raise ApiError(400, "Body permintaan tidak bisa dibaca.")
    raw = stream.read(length)
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ApiError(400, "Body permintaan harus berupa JSON yang valid.") from exc
    if not isinstance(payload, dict):
        raise ApiError(400, "Body permintaan harus berupa objek JSON.")
    return payload


def _handle_admin_request(
    environ: dict[str, Any], start_response: StartResponse, action: str
) -> list[bytes]:
    payload = _read_json_body(environ)
    week_query = payload.get("week")
    if not isinstance(week_query, str) or not week_query.strip():
        raise ApiError(400, "Field 'week' wajib diisi.")
    password = str(environ.get("HTTP_X_CODERO_ADMIN_PASSWORD", "") or "")

    if action == "buka":
        result = handle_admin_buka(
            week_query.strip(), password, durasi=payload.get("durasi")
        )
    else:
        result = handle_admin_tutup(week_query.strip(), password)
    return _json_response(start_response, 200, result)


def _handle_ambil_request(
    environ: dict[str, Any], start_response: StartResponse
) -> list[bytes]:
    payload = _read_json_body(environ)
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

    headers = [
        ("Content-Type", "application/zip"),
        ("Content-Length", str(len(zip_bytes))),
        ("Content-Disposition", 'attachment; filename="codero-week.zip"'),
        ("Cache-Control", "no-store"),
        ("X-Codero-Meta", meta_b64),
        ("Access-Control-Allow-Origin", "*"),
    ]
    start_response(_status_line(200), headers)
    return [zip_bytes]


def app(environ: dict[str, Any], start_response: StartResponse) -> Iterable[bytes]:
    path = str(environ.get("PATH_INFO", "") or "/").rstrip("/") or "/"
    method = str(environ.get("REQUEST_METHOD", "GET") or "GET").upper()

    if method == "OPTIONS":
        start_response(
            _status_line(204),
            [
                ("Content-Length", "0"),
                ("Access-Control-Allow-Origin", "*"),
                ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
                ("Access-Control-Allow-Headers", "Content-Type"),
            ],
        )
        return [b""]

    try:
        if path in {"/", "/api", "/api/index"}:
            if method != "GET":
                return _error_response(start_response, 405, "Metode tidak didukung.")
            return _json_response(
                start_response,
                200,
                {
                    "ok": True,
                    "service": "codero-api",
                    "endpoints": ["/api/list", "/api/ambil"],
                },
            )

        if path == "/api/list":
            if method != "GET":
                return _error_response(start_response, 405, "Gunakan metode GET untuk /api/list.")
            payload = handle_list()
            return _json_response(start_response, 200, {"ok": True, **payload})

        if path == "/api/ambil":
            if method != "POST":
                return _error_response(start_response, 405, "Gunakan metode POST untuk /api/ambil.")
            return _handle_ambil_request(environ, start_response)

        if path == "/api/admin/buka":
            if method != "POST":
                return _error_response(
                    start_response, 405, "Gunakan metode POST untuk /api/admin/buka."
                )
            return _handle_admin_request(environ, start_response, "buka")

        if path == "/api/admin/tutup":
            if method != "POST":
                return _error_response(
                    start_response, 405, "Gunakan metode POST untuk /api/admin/tutup."
                )
            return _handle_admin_request(environ, start_response, "tutup")

        return _error_response(start_response, 404, "Endpoint tidak ditemukan.")
    except ApiError as exc:
        return _error_response(start_response, exc.status, exc.message)
    except Exception:
        traceback.print_exc()
        return _error_response(
            start_response, 500, "Terjadi kesalahan internal di server Codero."
        )
