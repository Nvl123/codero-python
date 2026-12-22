"""Pengambil manifest dan materi mingguan (API server untuk murid, lokal untuk guru)."""

from __future__ import annotations

import base64
import io
import json
import shutil
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

from .config import (
    MARKER_FILENAME,
    get_api_base_url,
    get_local_repo_override,
)


class CoderoFetchError(RuntimeError):
    """Error ramah bahasa Indonesia saat mengambil materi kurikulum."""


def get_local_repo_dir(local_repo: str | Path | None = None) -> Path | None:
    local_dir = Path(local_repo).expanduser() if local_repo else None
    if local_dir is None:
        env_local = get_local_repo_override()
        if env_local:
            local_dir = Path(env_local).expanduser()
    return local_dir


def _api_http_error_message(exc: urllib.error.HTTPError) -> str:
    try:
        raw = exc.read()
    except Exception:
        raw = b""
    try:
        data = json.loads(raw.decode("utf-8"))
        if isinstance(data, dict) and data.get("error"):
            return str(data["error"])
    except Exception:
        pass
    if exc.code == 404:
        return (
            "Endpoint server Codero tidak ditemukan (HTTP 404).\n"
            f"Periksa URL server: {get_api_base_url()}"
        )
    return f"Server Codero menolak permintaan (HTTP {exc.code})."


def _api_request(
    path: str,
    *,
    payload: dict[str, Any] | None = None,
    timeout: int = 90,
    extra_headers: dict[str, str] | None = None,
) -> tuple[bytes, dict[str, str]]:
    base_url = get_api_base_url()
    url = f"{base_url}{path}"
    data = None
    headers = {
        "User-Agent": "codero-cli/1.0",
        "Cache-Control": "no-cache",
    }
    if extra_headers:
        headers.update(extra_headers)
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            return body, resp_headers
    except urllib.error.HTTPError as exc:
        raise CoderoFetchError(_api_http_error_message(exc)) from exc
    except urllib.error.URLError as exc:
        raise CoderoFetchError(
            "Tidak bisa terhubung ke server Codero.\n"
            f"URL server: {base_url}\n"
            f"Periksa koneksi internetmu lalu coba lagi. Detail: {exc.reason}"
        ) from exc
    except TimeoutError as exc:
        raise CoderoFetchError(
            "Server Codero tidak merespons (timeout). Coba lagi sebentar."
        ) from exc


def load_manifest_local(local_dir: Path) -> dict[str, Any]:
    manifest_path = local_dir / "weeks" / "manifest.json"
    if not manifest_path.is_file():
        raise CoderoFetchError(f"File manifest lokal tidak ditemukan: {manifest_path}")
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CoderoFetchError(f"Isi manifest.json tidak valid: {exc}") from exc
    if not isinstance(data, dict):
        raise CoderoFetchError("Isi manifest.json harus berupa objek JSON.")
    return data


def load_manifest(local_repo: str | Path | None = None) -> dict[str, Any]:
    local_dir = get_local_repo_dir(local_repo)
    if local_dir is not None:
        return load_manifest_local(local_dir)

    body, _ = _api_request("/api/list", timeout=30)
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CoderoFetchError(
            f"Format daftar misi dari server Codero tidak valid: {exc}"
        ) from exc
    if not isinstance(data, dict):
        raise CoderoFetchError("Format daftar misi dari server Codero tidak valid.")
    return data


def _norm_key(value: str) -> str:
    return str(value or "").strip().lower().replace("-", "_").replace(" ", "_")


def _material_root(kind: str) -> str:
    return "challenges" if kind == "challenge" else "weeks"


def iter_material_entries(manifest: dict[str, Any]):
    for kind, key in (("week", "weeks"), ("challenge", "challenges")):
        entries = manifest.get(key) or []
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if isinstance(entry, dict):
                yield kind, entry


def resolve_entry(manifest: dict[str, Any], query: str) -> tuple[str, dict[str, Any]]:
    q = _norm_key(query)
    if not q:
        raise CoderoFetchError(
            "Sebutkan nama week atau challenge yang ingin diambil, contoh: codero ambil week1"
        )

    for kind, entry in iter_material_entries(manifest):
        number = str(entry.get("number", ""))
        candidates = [
            entry.get("id", ""),
            entry.get("folder", ""),
            entry.get("target_dir", ""),
            number,
            f"{int(number):02d}" if number.isdigit() else "",
            *(entry.get("aliases") or []),
        ]
        if any(_norm_key(c) == q for c in candidates if c):
            return kind, entry

    available = ", ".join(
        str(entry.get("id", "?")) for _, entry in iter_material_entries(manifest)
    ) or "(belum ada)"
    raise CoderoFetchError(
        f"Week atau challenge '{query}' belum tersedia.\n"
        f"Daftar materi yang tersedia: {available}\n"
        "Ketik 'codero list' untuk melihat detailnya."
    )


def resolve_week(manifest: dict[str, Any], query: str) -> dict[str, Any]:
    """Kompatibilitas: kembalikan entri week/challenge saja."""
    _, entry = resolve_entry(manifest, query)
    return entry


def _write_marker(target_dir: Path, week_entry: dict[str, Any]) -> None:
    marker = {
        "kind": week_entry.get("kind", "week"),
        "week_id": week_entry.get("id", ""),
        "folder": week_entry.get("folder", ""),
        "target_dir": week_entry.get("target_dir", target_dir.name),
        "title": week_entry.get("title", ""),
        "checker": week_entry.get("checker", ""),
    }
    (target_dir / MARKER_FILENAME).write_text(
        json.dumps(marker, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _prepare_target_dir(dest_parent: Path, dir_name: str, overwrite: bool) -> Path:
    safe_name = dir_name.strip().replace("\\", "/")
    if not safe_name or "/" in safe_name or safe_name in {".", ".."}:
        raise CoderoFetchError(f"Nama folder tujuan tidak valid: {dir_name!r}")
    target = (dest_parent / safe_name).resolve()
    if target.exists():
        if not overwrite:
            raise CoderoFetchError(
                f"Folder '{target.name}' sudah ada!\n"
                "Untuk melindungi kodemu, folder tidak ditimpa otomatis.\n"
                "• Simpan ke folder baru : codero ambil <week> --ke nama_folder_baru\n"
                "• Timpa dengan versi baru: codero ambil <week> --ulang"
            )
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink()
    target.mkdir(parents=True, exist_ok=True)
    return target


def fetch_week_local(
    week_entry: dict[str, Any],
    dest_parent: Path | None = None,
    dest_name: str | None = None,
    overwrite: bool = False,
    local_repo: str | Path | None = None,
    kind: str = "week",
) -> tuple[Path, list[str]]:
    parent = (dest_parent or Path.cwd()).resolve()
    folder_name = str(week_entry.get("folder", "")).strip()
    if not folder_name:
        raise CoderoFetchError("Entri manifest tidak memiliki field 'folder'.")
    local_dir = get_local_repo_dir(local_repo)
    if local_dir is None:
        raise CoderoFetchError("Mode lokal membutuhkan path repo kurikulum (--lokal).")

    chosen_name = (dest_name or week_entry.get("target_dir") or folder_name).strip()
    target_dir = _prepare_target_dir(parent, chosen_name, overwrite=overwrite)

    try:
        src_dir = (local_dir / _material_root(kind) / folder_name).resolve()
        if not src_dir.is_dir():
            raise CoderoFetchError(f"Folder sumber lokal tidak ditemukan: {src_dir}")
        extracted: list[str] = []
        for item in sorted(src_dir.rglob("*")):
            if item.is_dir() or item.name == MARKER_FILENAME:
                continue
            if "__pycache__" in item.parts:
                continue
            rel = item.relative_to(src_dir)
            dest_file = target_dir / rel
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest_file)
            extracted.append(rel.as_posix())
        if not extracted:
            raise CoderoFetchError(f"Folder lokal '{src_dir}' kosong.")
        _write_marker(target_dir, {**week_entry, "kind": kind})
        return target_dir, extracted
    except Exception:
        if target_dir.exists() and not any(target_dir.iterdir()):
            shutil.rmtree(target_dir, ignore_errors=True)
        raise


def extract_week_from_zip_bytes(zip_bytes: bytes, target_dir: Path) -> list[str]:
    """Ekstrak ZIP materi dari server ke folder tujuan dengan pengecekan path aman."""
    extracted: list[str] = []
    target_resolved = target_dir.resolve()

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for info in zf.infolist():
            name = info.filename.replace("\\", "/")
            if info.is_dir() or name.endswith("/"):
                continue
            rel_parts = PurePosixPath(name).parts
            if any(part in {"", ".", ".."} for part in rel_parts):
                raise CoderoFetchError(f"Terdeteksi path tidak aman di arsip: {name}")

            dest_file = (target_resolved.joinpath(*rel_parts)).resolve()
            try:
                dest_file.relative_to(target_resolved)
            except ValueError as exc:
                raise CoderoFetchError(f"Terdeteksi path traversal di arsip: {name}") from exc

            dest_file.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, dest_file.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            extracted.append(PurePosixPath(*rel_parts).as_posix())

    if not extracted:
        raise CoderoFetchError("Arsip materi dari server kosong.")
    return sorted(extracted)


def admin_week_action(
    action: str,
    week: str,
    password: str,
    durasi: int | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"week": week}
    if durasi is not None:
        payload["durasi"] = durasi
    body, _ = _api_request(
        f"/api/admin/{action}",
        payload=payload,
        timeout=60,
        extra_headers={"X-Codero-Admin-Password": password},
    )
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CoderoFetchError(
            f"Respons server Codero untuk aksi admin tidak valid: {exc}"
        ) from exc
    if not isinstance(data, dict):
        raise CoderoFetchError("Respons server Codero untuk aksi admin tidak valid.")
    return data


def fetch_week_remote(
    week_query: str,
    kode: str | None = None,
    dest_parent: Path | None = None,
    dest_name: str | None = None,
    overwrite: bool = False,
) -> tuple[Path, list[str], dict[str, Any]]:
    parent = (dest_parent or Path.cwd()).resolve()
    payload: dict[str, Any] = {"week": week_query}
    if kode is not None and str(kode).strip():
        payload["kode"] = str(kode)

    zip_bytes, headers = _api_request("/api/ambil", payload=payload, timeout=120)

    meta_b64 = headers.get("x-codero-meta", "")
    if not meta_b64:
        raise CoderoFetchError(
            "Respons server Codero tidak lengkap (metadata week tidak ditemukan)."
        )
    try:
        meta = json.loads(base64.b64decode(meta_b64).decode("utf-8"))
    except Exception as exc:
        raise CoderoFetchError("Metadata week dari server Codero tidak valid.") from exc
    if not isinstance(meta, dict):
        raise CoderoFetchError("Metadata week dari server Codero tidak valid.")

    folder_name = str(meta.get("folder", "")).strip()
    if not folder_name:
        raise CoderoFetchError("Server Codero tidak mengirim info folder week.")

    chosen_name = (dest_name or meta.get("target_dir") or folder_name).strip()
    target_dir = _prepare_target_dir(parent, chosen_name, overwrite=overwrite)

    try:
        extracted = extract_week_from_zip_bytes(zip_bytes, target_dir)
        _write_marker(target_dir, meta)
        return target_dir, extracted, meta
    except Exception:
        shutil.rmtree(target_dir, ignore_errors=True)
        raise
