"""Pengambil manifest dan materi mingguan dari GitHub (pure stdlib)."""

from __future__ import annotations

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
    get_archive_zip_url,
    get_local_repo_override,
    get_manifest_url,
)


class CoderoFetchError(RuntimeError):
    """Error ramah bahasa Indonesia saat mengambil materi kurikulum."""


def _http_get_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "codero-cli/1.0",
            "Cache-Control": "no-cache",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise CoderoFetchError(
                f"Materi tidak ditemukan di GitHub (HTTP 404).\n"
                f"Pastikan repo kurikulum sudah Public dan URL ini valid:\n  {url}"
            ) from exc
        raise CoderoFetchError(f"Gagal mengunduh dari GitHub (HTTP {exc.code}): {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise CoderoFetchError(
            "Tidak bisa terhubung ke GitHub.\n"
            f"Periksa koneksi internetmu lalu coba lagi. Detail: {exc.reason}"
        ) from exc


def load_manifest(local_repo: str | Path | None = None) -> dict[str, Any]:
    local_dir = Path(local_repo).expanduser() if local_repo else None
    if local_dir is None:
        env_local = get_local_repo_override()
        if env_local:
            local_dir = Path(env_local).expanduser()

    if local_dir is not None:
        manifest_path = local_dir / "weeks" / "manifest.json"
        if not manifest_path.is_file():
            raise CoderoFetchError(f"File manifest lokal tidak ditemukan: {manifest_path}")
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CoderoFetchError(f"Isi manifest.json tidak valid: {exc}") from exc
        return data

    url = get_manifest_url()
    raw = _http_get_bytes(url, timeout=15)
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CoderoFetchError(f"Format manifest.json di GitHub tidak valid: {exc}") from exc
    return data


def _norm_key(value: str) -> str:
    return str(value or "").strip().lower().replace("-", "_").replace(" ", "_")


def resolve_week(manifest: dict[str, Any], query: str) -> dict[str, Any]:
    weeks = manifest.get("weeks") or []
    q = _norm_key(query)
    if not q:
        raise CoderoFetchError("Sebutkan nama week yang ingin diambil, contoh: codero ambil week1")

    for entry in weeks:
        candidates = [
            entry.get("id", ""),
            entry.get("folder", ""),
            entry.get("target_dir", ""),
            str(entry.get("number", "")),
            f"{int(entry['number']):02d}" if str(entry.get("number", "")).isdigit() else "",
            *(entry.get("aliases") or []),
        ]
        if any(_norm_key(c) == q for c in candidates if c):
            return entry

    available = ", ".join(str(w.get("id", "?")) for w in weeks) or "(belum ada)"
    raise CoderoFetchError(
        f"Week '{query}' belum tersedia.\n"
        f"Daftar week yang tersedia: {available}\n"
        "Ketik 'codero list' untuk melihat detailnya."
    )


def _write_marker(target_dir: Path, week_entry: dict[str, Any]) -> None:
    marker = {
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


def extract_week_from_zip_bytes(
    zip_bytes: bytes,
    week_folder: str,
    target_dir: Path,
) -> list[str]:
    """Ekstrak hanya file di dalam weeks/<week_folder>/ dari ZIP arsip GitHub."""
    clean_folder = week_folder.strip("/").replace("\\", "/")
    needle = f"weeks/{clean_folder}/"
    extracted: list[str] = []
    target_resolved = target_dir.resolve()

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for info in zf.infolist():
            name = info.filename.replace("\\", "/")
            # Hindari entry folder atau nama kosong
            if info.is_dir() or name.endswith("/"):
                continue

            # GitHub archive memiliki 1 folder root, contoh: codero-python-main/weeks/...
            idx = name.find(needle)
            if idx == -1:
                continue
            prefix = name[:idx]
            if prefix.count("/") > 1 or ("/" in prefix and not prefix.endswith("/")):
                continue

            rel_str = name[idx + len(needle) :]
            if not rel_str:
                continue

            rel_parts = PurePosixPath(rel_str).parts
            if any(part in {"", ".", ".."} for part in rel_parts):
                raise CoderoFetchError(f"Terdeteksi path tidak aman di arsip: {name}")

            dest_file = (target_resolved.joinpath(*rel_parts)).resolve()
            if not str(dest_file).startswith(str(target_resolved)):
                raise CoderoFetchError(f"Terdeteksi path traversal di arsip: {name}")

            dest_file.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, dest_file.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            extracted.append(rel_str)

    if not extracted:
        raise CoderoFetchError(
            f"Folder 'weeks/{clean_folder}' tidak ditemukan di arsip repo GitHub."
        )
    return sorted(extracted)


def fetch_week(
    week_entry: dict[str, Any],
    dest_parent: Path | None = None,
    dest_name: str | None = None,
    overwrite: bool = False,
    local_repo: str | Path | None = None,
) -> tuple[Path, list[str]]:
    parent = (dest_parent or Path.cwd()).resolve()
    folder_name = str(week_entry.get("folder", "")).strip()
    if not folder_name:
        raise CoderoFetchError("Entri manifest tidak memiliki field 'folder'.")

    chosen_name = (dest_name or week_entry.get("target_dir") or folder_name).strip()
    target_dir = _prepare_target_dir(parent, chosen_name, overwrite=overwrite)

    local_dir = Path(local_repo).expanduser() if local_repo else None
    if local_dir is None:
        env_local = get_local_repo_override()
        if env_local:
            local_dir = Path(env_local).expanduser()

    try:
        if local_dir is not None:
            src_dir = (local_dir / "weeks" / folder_name).resolve()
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
        else:
            zip_url = get_archive_zip_url()
            zip_bytes = _http_get_bytes(zip_url, timeout=45)
            extracted = extract_week_from_zip_bytes(zip_bytes, folder_name, target_dir)

        _write_marker(target_dir, week_entry)
        return target_dir, extracted
    except Exception:
        # Bersihkan folder kosong/setengah jadi jika gagal saat download/ekstrak
        if target_dir.exists() and not any(target_dir.iterdir()):
            shutil.rmtree(target_dir, ignore_errors=True)
        raise
