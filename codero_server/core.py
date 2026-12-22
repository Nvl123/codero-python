"""Logika inti server pengaman Codero.

Server ini membaca manifest & materi dari repo private `codero-weeks`
(memakai GitHub API + token di Environment Variables Vercel) dan hanya
mengirim materi bila jadwal/kode akses week sudah lolos.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import io
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any

WIB = timezone(timedelta(hours=7))
BULAN_ID = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
)

DEFAULT_REPO = "Nvl123/codero-weeks"
DEFAULT_BRANCH = "main"
MARKER_FILENAME = ".codero-week.json"


class ApiError(Exception):
    """Error dengan status HTTP yang ramah untuk ditampilkan ke murid/guru."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


# ---------------------------------------------------------------------------
# Konfigurasi environment
# ---------------------------------------------------------------------------


def _github_token() -> str:
    return os.environ.get("CODERO_GITHUB_TOKEN", "").strip()


def _github_repo() -> str:
    return os.environ.get("CODERO_GITHUB_REPO", "").strip() or DEFAULT_REPO


def _github_branch() -> str:
    return os.environ.get("CODERO_GITHUB_BRANCH", "").strip() or DEFAULT_BRANCH


def _github_api_base() -> str:
    return os.environ.get("CODERO_GITHUB_API_BASE", "https://api.github.com").rstrip("/")


def _local_weeks_dir() -> Path | None:
    raw = os.environ.get("CODERO_WEEKS_LOCAL_DIR", "").strip()
    return Path(raw).expanduser() if raw else None


# ---------------------------------------------------------------------------
# Pengambilan data dari repo private (atau folder lokal saat dev/test)
# ---------------------------------------------------------------------------


def _github_get(url: str, accept: str = "application/vnd.github+json") -> bytes:
    token = _github_token()
    if not token:
        raise ApiError(
            500,
            "Server Codero belum dikonfigurasi: environment variable "
            "CODERO_GITHUB_TOKEN belum diisi di Vercel.",
        )
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": accept,
            "User-Agent": "codero-server/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise ApiError(
                500,
                f"Server gagal membaca repo private di GitHub (HTTP {exc.code}). "
                "Periksa izin CODERO_GITHUB_TOKEN (Contents: Read and write).",
            ) from exc
        if exc.code == 404:
            raise ApiError(
                500,
                f"Repo/branch materi tidak ditemukan di GitHub (HTTP 404): "
                f"{_github_repo()} ({_github_branch()}).",
            ) from exc
        raise ApiError(
            500, f"Gagal mengambil data dari GitHub (HTTP {exc.code})."
        ) from exc
    except urllib.error.URLError as exc:
        raise ApiError(
            500, f"Server Codero tidak bisa terhubung ke GitHub: {exc.reason}"
        ) from exc


def _github_json(url: str, accept: str = "application/vnd.github+json") -> Any:
    raw = _github_get(url, accept=accept)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ApiError(500, f"Respons GitHub tidak valid: {exc}") from exc


def _github_put_json(url: str, payload: dict[str, Any]) -> bytes:
    token = _github_token()
    if not token:
        raise ApiError(
            500,
            "Server Codero belum dikonfigurasi: environment variable "
            "CODERO_GITHUB_TOKEN belum diisi di Vercel.",
        )
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="PUT",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "codero-server/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise ApiError(
                500,
                f"Server gagal menulis manifest ke repo private (HTTP {exc.code}). "
                "Periksa izin CODERO_GITHUB_TOKEN (Contents: Read and write).",
            ) from exc
        if exc.code == 404:
            raise ApiError(
                500,
                f"Manifest tidak ditemukan di GitHub (HTTP 404): {_github_repo()} "
                f"({_github_branch()}).",
            ) from exc
        if exc.code == 409:
            raise ApiError(
                409, "Manifest baru saja berubah di GitHub (konflik). Coba lagi."
            ) from exc
        raise ApiError(
            500, f"Gagal menyimpan perubahan manifest ke GitHub (HTTP {exc.code})."
        ) from exc
    except urllib.error.URLError as exc:
        raise ApiError(
            500, f"Server Codero tidak bisa terhubung ke GitHub: {exc.reason}"
        ) from exc


def _load_manifest_for_update() -> tuple[dict[str, Any], str | None]:
    """Ambil manifest beserta SHA blob GitHub (None untuk mode lokal)."""
    local_dir = _local_weeks_dir()
    if local_dir is not None:
        return load_manifest(), None

    api_base = _github_api_base()
    repo = urllib.parse.quote(_github_repo(), safe="/")
    branch = urllib.parse.quote(_github_branch(), safe="")
    url = f"{api_base}/repos/{repo}/contents/weeks/manifest.json?ref={branch}"
    data = _github_json(url)
    if not isinstance(data, dict):
        raise ApiError(500, "Respons GitHub untuk manifest tidak valid.")
    sha = str(data.get("sha", "")).strip()
    content = data.get("content")
    if not sha or not isinstance(content, str):
        raise ApiError(500, "Manifest dari GitHub tidak memiliki isi/SHA yang valid.")
    try:
        manifest = json.loads(base64.b64decode(content).decode("utf-8"))
    except Exception as exc:
        raise ApiError(500, f"Isi manifest.json di GitHub tidak valid: {exc}") from exc
    if not isinstance(manifest, dict):
        raise ApiError(500, "Isi manifest.json harus berupa objek JSON.")
    return manifest, sha


def _save_manifest_for_update(
    manifest: dict[str, Any], sha: str | None, message: str
) -> None:
    serialized = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    local_dir = _local_weeks_dir()
    if local_dir is not None:
        manifest_path = local_dir / "weeks" / "manifest.json"
        try:
            manifest_path.write_text(serialized, encoding="utf-8")
        except OSError as exc:
            raise ApiError(500, f"Gagal menulis manifest lokal: {exc}") from exc
        return

    api_base = _github_api_base()
    repo = urllib.parse.quote(_github_repo(), safe="/")
    url = f"{api_base}/repos/{repo}/contents/weeks/manifest.json"
    payload: dict[str, Any] = {
        "message": message,
        "content": base64.b64encode(serialized.encode("utf-8")).decode("ascii"),
        "branch": _github_branch(),
    }
    if sha:
        payload["sha"] = sha
    _github_put_json(url, payload)


def load_manifest() -> dict[str, Any]:
    local_dir = _local_weeks_dir()
    if local_dir is not None:
        manifest_path = local_dir / "weeks" / "manifest.json"
        if not manifest_path.is_file():
            raise ApiError(500, f"Manifest lokal tidak ditemukan: {manifest_path}")
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ApiError(500, f"Isi manifest.json lokal tidak valid: {exc}") from exc
        if not isinstance(data, dict):
            raise ApiError(500, "Isi manifest.json harus berupa objek JSON.")
        return data

    repo = urllib.parse.quote(_github_repo(), safe="/")
    branch = urllib.parse.quote(_github_branch(), safe="")
    url = (
        f"{_github_api_base()}/repos/{repo}/contents/weeks/manifest.json"
        f"?ref={branch}"
    )
    raw = _github_get(url, accept="application/vnd.github.raw+json")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ApiError(500, f"Format manifest.json di repo private tidak valid: {exc}") from exc
    if not isinstance(data, dict):
        raise ApiError(500, "Isi manifest.json harus berupa objek JSON.")
    return data


def _material_root(kind: str) -> str:
    return "challenges" if kind == "challenge" else "weeks"


def _material_label(kind: str) -> str:
    return "Challenge" if kind == "challenge" else "Week"


def _read_week_files_local(
    local_dir: Path, folder_name: str, kind: str = "week"
) -> list[tuple[str, bytes]]:
    src_dir = local_dir / _material_root(kind) / folder_name
    if not src_dir.is_dir():
        raise ApiError(404, f"Folder materi '{folder_name}' tidak ditemukan di repo lokal.")
    files: list[tuple[str, bytes]] = []
    for item in sorted(src_dir.rglob("*")):
        if item.is_dir():
            continue
        if "__pycache__" in item.parts or item.name == MARKER_FILENAME:
            continue
        rel = item.relative_to(src_dir).as_posix()
        files.append((rel, item.read_bytes()))
    return files


def _read_week_files_github(folder_name: str, kind: str = "week") -> list[tuple[str, bytes]]:
    api_base = _github_api_base()
    repo = urllib.parse.quote(_github_repo(), safe="/")
    branch = urllib.parse.quote(_github_branch(), safe="")
    tree_url = f"{api_base}/repos/{repo}/git/trees/{branch}?recursive=1"
    tree_data = _github_json(tree_url)
    tree = tree_data.get("tree") if isinstance(tree_data, dict) else None
    if not isinstance(tree, list):
        raise ApiError(500, "Struktur repo private tidak bisa dibaca dari GitHub.")
    if tree_data.get("truncated"):
        raise ApiError(500, "Daftar file repo private terlalu besar untuk dibaca.")

    prefix = f"{_material_root(kind)}/{folder_name}/"
    matches = [
        item
        for item in tree
        if isinstance(item, dict)
        and item.get("type") == "blob"
        and str(item.get("path", "")).startswith(prefix)
    ]
    if not matches:
        label = "Challenge" if kind == "challenge" else "Materi week"
        raise ApiError(404, f"{label} '{folder_name}' tidak ditemukan di repo private.")

    files: list[tuple[str, bytes]] = []
    for item in sorted(matches, key=lambda x: str(x.get("path", ""))):
        path = str(item.get("path", ""))
        rel = path[len(prefix) :]
        if not rel or rel == MARKER_FILENAME:
            continue
        parts = PurePosixPath(rel).parts
        if any(part in {"", ".", ".."} for part in parts):
            raise ApiError(500, f"Path file tidak aman di repo private: {path}")
        if "__pycache__" in parts or rel.endswith(".pyc"):
            continue
        sha = str(item.get("sha", "")).strip()
        if not sha:
            continue
        blob_url = f"{api_base}/repos/{repo}/git/blobs/{urllib.parse.quote(sha, safe='')}"
        blob = _github_json(blob_url)
        if not isinstance(blob, dict) or blob.get("encoding") != "base64":
            raise ApiError(500, f"Format blob GitHub untuk '{path}' tidak dikenali.")
        try:
            content = base64.b64decode(str(blob.get("content", "")))
        except Exception as exc:
            raise ApiError(500, f"Gagal decode isi file '{path}' dari GitHub.") from exc
        files.append((PurePosixPath(*parts).as_posix(), content))
    if not files:
        raise ApiError(404, f"Folder materi '{folder_name}' kosong.")
    return files


def read_week_files(folder_name: str, kind: str = "week") -> list[tuple[str, bytes]]:
    local_dir = _local_weeks_dir()
    if local_dir is not None:
        return _read_week_files_local(local_dir, folder_name, kind)
    return _read_week_files_github(folder_name, kind)


def _build_zip(files: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in files:
            zf.writestr(rel, data)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Resolusi week & pengecekan akses
# ---------------------------------------------------------------------------


def _norm_key(value: Any) -> str:
    return str(value or "").strip().lower().replace("-", "_").replace(" ", "_")


def iter_material_entries(manifest: dict[str, Any]):
    """Yield (kind, entry) untuk semua week dan challenge di manifest."""
    for kind, key in (("week", "weeks"), ("challenge", "challenges")):
        entries = manifest.get(key) or []
        if not isinstance(entries, list):
            raise ApiError(500, f"Field '{key}' di manifest harus berupa list.")
        for entry in entries:
            if isinstance(entry, dict):
                yield kind, entry


def resolve_entry(manifest: dict[str, Any], query: str) -> tuple[str, dict[str, Any]]:
    q = _norm_key(query)
    if not q:
        raise ApiError(
            400,
            "Sebutkan nama week atau challenge yang ingin diambil, contoh: codero ambil week1",
        )

    for kind, entry in iter_material_entries(manifest):
        number = str(entry.get("number") or "")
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
    raise ApiError(
        404,
        f"Week atau challenge '{query}' tidak ditemukan.\n"
        f"Daftar materi yang tersedia: {available}\n"
        "Ketik 'codero list' untuk melihat detailnya.",
    )


def resolve_week(manifest: dict[str, Any], query: str) -> dict[str, Any]:
    """Kompatibilitas: kembalikan entri week/challenge saja."""
    _, entry = resolve_entry(manifest, query)
    return entry


def _parse_dt(value: Any, label: str) -> datetime | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ApiError(500, f"Nilai '{label}' di manifest harus berupa teks tanggal ISO 8601.")
    text = value.strip()
    if not text:
        return None
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ApiError(
            500,
            f"Format '{label}' di manifest tidak valid: {value!r}. "
            "Gunakan ISO 8601, contoh 2026-12-27T09:00:00+07:00.",
        ) from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=WIB)
    return dt


def format_wib(dt: datetime) -> str:
    local = dt.astimezone(WIB)
    return f"{local.day} {BULAN_ID[local.month - 1]} {local.year} {local:%H:%M} WIB"


def _normalize_mode(access: dict[str, Any], week_id: str) -> str:
    raw = access.get("mode", "closed")
    if not isinstance(raw, str):
        raise ApiError(500, f"Mode akses week '{week_id}' harus berupa teks.")
    mode = raw.strip().lower().replace(" ", "_").replace("-", "_")
    aliases = {
        "": "closed",
        "always": "always",
        "bebas": "always",
        "schedule": "schedule",
        "jadwal": "schedule",
        "closed": "closed",
        "tutup": "closed",
        "ditutup": "closed",
        "key": "key",
        "kunci": "key",
        "code": "key",
        "kode": "key",
        "schedule_or_key": "schedule_or_key",
        "schedule+key": "schedule_or_key",
        "schedule_key": "schedule_or_key",
        "jadwal_atau_kunci": "schedule_or_key",
        "jadwal+kunci": "schedule_or_key",
    }
    mode = aliases.get(mode, "")
    if not mode:
        raise ApiError(
            500,
            f"Mode akses week '{week_id}' tidak dikenal: {raw!r}. "
            "Gunakan: always, closed, schedule, key, atau schedule_or_key.",
        )
    return mode


def _verify_code(access: dict[str, Any], code: str | None, week_id: str) -> bool:
    expected = str(access.get("code_hash") or "").strip().lower()
    if not expected:
        raise ApiError(
            500,
            f"Week '{week_id}' memakai mode kunci, tetapi 'code_hash' belum diisi di manifest.",
        )
    if not code:
        return False
    actual = hashlib.sha256(str(code).encode("utf-8")).hexdigest()
    return hmac.compare_digest(actual, expected)


def _window_state(
    open_dt: datetime | None, close_dt: datetime | None, now_dt: datetime
) -> str:
    if open_dt is not None and now_dt < open_dt:
        return "before"
    if close_dt is not None and now_dt > close_dt:
        return "after"
    return "inside"


def evaluate_access(
    entry: dict[str, Any],
    code: str | None = None,
    now: datetime | None = None,
    kind: str = "week",
) -> dict[str, Any]:
    week_id = str(entry.get("id", "?"))
    label = _material_label(kind)
    now_dt = now or datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)
    access = entry.get("access")
    implicit_closed = access is None or (
        isinstance(access, dict)
        and not str(access.get("mode", "") or "").strip()
    )
    if access is None:
        access = {}
    if not isinstance(access, dict):
        raise ApiError(500, f"Konfigurasi 'access' {label.lower()} '{week_id}' harus berupa objek JSON.")

    mode = _normalize_mode(access, week_id)
    open_dt = _parse_dt(access.get("open_at"), "open_at")
    close_dt = _parse_dt(access.get("close_at"), "close_at")
    state = _window_state(open_dt, close_dt, now_dt)

    allowed = False
    message = ""

    if mode == "always":
        allowed = True
    elif mode == "closed":
        allowed = False
        if implicit_closed:
            message = f"{label} '{week_id}' masih terkunci. Guru belum membukanya."
        else:
            message = f"{label} '{week_id}' sedang ditutup oleh guru."
    elif mode == "schedule":
        if state == "inside":
            allowed = True
        elif state == "before" and open_dt is not None:
            message = f"{label} '{week_id}' masih terkunci. Dibuka pada {format_wib(open_dt)}."
        elif state == "after" and close_dt is not None:
            message = f"{label} '{week_id}' sudah ditutup sejak {format_wib(close_dt)}."
        else:
            allowed = True
    elif mode == "key":
        if _verify_code(access, code, week_id):
            allowed = True
        elif code:
            message = f"Kode untuk {label.lower()} '{week_id}' salah."
        else:
            message = (
                f"{label} '{week_id}' terkunci. Masukkan kode dari guru: "
                f"codero ambil {week_id} --kode KODE"
            )
    elif mode == "schedule_or_key":
        if state == "inside":
            allowed = True
        elif code and _verify_code(access, code, week_id):
            allowed = True
        elif code:
            message = f"Kode untuk {label.lower()} '{week_id}' salah."
        elif state == "before" and open_dt is not None:
            message = (
                f"{label} '{week_id}' masih terkunci. Dibuka pada {format_wib(open_dt)} "
                "(atau buka paksa dengan --kode)."
            )
        elif state == "after" and close_dt is not None:
            message = (
                f"{label} '{week_id}' sudah ditutup sejak {format_wib(close_dt)}. "
                "Untuk membuka lagi, gunakan --kode."
            )
        else:
            allowed = True

    return {
        "allowed": allowed,
        "status": "open" if allowed else "locked",
        "mode": mode,
        "open_at": open_dt,
        "close_at": close_dt,
        "open_at_label": format_wib(open_dt) if open_dt else None,
        "close_at_label": format_wib(close_dt) if close_dt else None,
        "message": "" if allowed else message,
    }


# ---------------------------------------------------------------------------
# Handler level API
# ---------------------------------------------------------------------------


def _build_list_item(
    kind: str, entry: dict[str, Any], now: datetime | None
) -> dict[str, Any]:
    access = evaluate_access(entry, None, now, kind=kind)
    is_open = bool(access["allowed"])
    return {
        "kind": kind,
        "id": str(entry.get("id", "")),
        "number": entry.get("number"),
        "title": str(entry.get("title", entry.get("id", ""))),
        "target_dir": str(
            entry.get("target_dir", entry.get("folder", "")) or ""
        ),
        "summary": str(entry.get("summary", "")) if is_open else "",
        "checker": str(entry.get("checker", "")),
        "status": "open" if is_open else "locked",
        "note": "" if is_open else access["message"],
        "open_at": access["open_at_label"],
        "close_at": access["close_at_label"],
    }


def build_list_payload(
    manifest: dict[str, Any], now: datetime | None = None
) -> dict[str, Any]:
    weeks_out: list[dict[str, Any]] = []
    challenges_out: list[dict[str, Any]] = []
    for kind, entry in iter_material_entries(manifest):
        item = _build_list_item(kind, entry, now)
        if kind == "challenge":
            challenges_out.append(item)
        else:
            weeks_out.append(item)
    return {
        "curriculum": manifest.get("curriculum", "Codero Python"),
        "version": manifest.get("version", 1),
        "weeks": weeks_out,
        "challenges": challenges_out,
    }


def handle_list(now: datetime | None = None) -> dict[str, Any]:
    return build_list_payload(load_manifest(), now=now)


def _verify_admin_password(password: str | None) -> None:
    expected = os.environ.get("CODERO_ADMIN_PASSWORD", "").strip()
    if not expected:
        raise ApiError(
            500,
            "Server Codero belum dikonfigurasi: environment variable "
            "CODERO_ADMIN_PASSWORD belum diisi di Vercel.",
        )
    provided = str(password or "")
    if not provided or not hmac.compare_digest(
        provided.encode("utf-8"), expected.encode("utf-8")
    ):
        raise ApiError(401, "Password admin salah.")


def handle_admin_buka(
    week_query: str,
    password: str | None,
    durasi: Any = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    _verify_admin_password(password)
    now_dt = now or datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)

    if durasi is not None:
        if isinstance(durasi, bool) or not isinstance(durasi, (int, float)):
            raise ApiError(400, "Durasi harus berupa angka menit lebih dari 0.")
        if int(durasi) != durasi or int(durasi) <= 0:
            raise ApiError(400, "Durasi harus berupa angka menit lebih dari 0.")
        close_dt = now_dt + timedelta(minutes=int(durasi))
        access: dict[str, Any] = {
            "mode": "schedule",
            "open_at": now_dt.isoformat(),
            "close_at": close_dt.isoformat(),
        }
        detail = f"terbuka selama {int(durasi)} menit (sampai {format_wib(close_dt)})"
    else:
        access = {"mode": "always"}
        detail = "terbuka"

    manifest, sha = _load_manifest_for_update()
    kind, entry = resolve_entry(manifest, week_query)
    label = _material_label(kind)
    week_id = str(entry.get("id", week_query))
    entry["access"] = access
    _save_manifest_for_update(manifest, sha, f"admin: buka {week_id}")
    return {
        "ok": True,
        "action": "buka",
        "kind": kind,
        "week": week_id,
        "status": "open",
        "access": access,
        "message": f"{label} '{week_id}' sekarang {detail}.",
    }


def handle_admin_tutup(
    week_query: str,
    password: str | None,
    now: datetime | None = None,
) -> dict[str, Any]:
    _verify_admin_password(password)
    manifest, sha = _load_manifest_for_update()
    kind, entry = resolve_entry(manifest, week_query)
    label = _material_label(kind)
    week_id = str(entry.get("id", week_query))
    entry["access"] = {"mode": "closed"}
    _save_manifest_for_update(manifest, sha, f"admin: tutup {week_id}")
    return {
        "ok": True,
        "action": "tutup",
        "kind": kind,
        "week": week_id,
        "status": "locked",
        "access": {"mode": "closed"},
        "message": f"{label} '{week_id}' sekarang ditutup.",
    }


def handle_ambil(
    week_query: str,
    code: str | None = None,
    now: datetime | None = None,
) -> tuple[bytes, dict[str, Any]]:
    manifest = load_manifest()
    kind, entry = resolve_entry(manifest, week_query)
    access = evaluate_access(entry, code, now=now, kind=kind)
    if not access["allowed"]:
        raise ApiError(403, access["message"])

    folder_name = str(entry.get("folder", "")).strip()
    if not folder_name or "/" in folder_name or "\\" in folder_name or ".." in folder_name:
        raise ApiError(500, f"Field 'folder' {_material_label(kind).lower()} '{entry.get('id', '?')}' tidak valid.")

    files = read_week_files(folder_name, kind=kind)
    zip_bytes = _build_zip(files)
    meta = {
        "kind": kind,
        "id": str(entry.get("id", "")),
        "folder": folder_name,
        "target_dir": str(entry.get("target_dir", folder_name) or folder_name),
        "title": str(entry.get("title", entry.get("id", ""))),
        "checker": str(entry.get("checker", "")),
    }
    return zip_bytes, meta
