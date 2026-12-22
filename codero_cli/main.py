"""Entrypoint CLI `codero` untuk kurikulum Python Codero."""

from __future__ import annotations

import argparse
import getpass
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__
from .banner import print_logo
from .checker import check_week_folder, format_check_report
from .config import get_pip_upgrade_url, get_repo_slug
from .fetcher import (
    CoderoFetchError,
    admin_week_action,
    fetch_week_local,
    fetch_week_remote,
    get_local_repo_dir,
    load_manifest,
    resolve_entry,
)


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _open_folder(folder: Path) -> None:
    target = folder.resolve()
    code_bin = shutil.which("code")
    if code_bin:
        try:
            subprocess.Popen(
                [code_bin, str(target)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"📂 Membuka di VS Code: {target}")
            return
        except Exception:
            pass

    if os.name == "nt":
        try:
            os.startfile(str(target))  # type: ignore[attr-defined]
            print(f"📂 Membuka folder di File Explorer: {target}")
            return
        except Exception:
            pass
    else:
        if sys.platform == "darwin":
            opener = shutil.which("open")
            label = "Finder"
        else:
            opener = shutil.which("xdg-open")
            label = "file manager"
        if opener:
            try:
                subprocess.Popen(
                    [opener, str(target)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                print(f"📂 Membuka folder di {label}: {target}")
                return
            except Exception:
                pass

    print(f"📂 Lokasi folder: {target}")


def _print_material_items(items: list[dict], empty_text: str, locked_label: str) -> None:
    for w in items:
        wid = w.get("id", "?")
        title = w.get("title", wid)
        target = w.get("target_dir", w.get("folder", ""))
        summary = w.get("summary", "")
        status = w.get("status")
        if status == "locked":
            print(f"\n• {wid}  →  folder: {target}  🔒 TERKUNCI")
            print(f"  {title}")
            note = w.get("note", "")
            if note:
                print(f"  {note}")
        else:
            badge = f"  ✅ {locked_label}" if status == "open" else ""
            print(f"\n• {wid}  →  folder: {target}{badge}")
            print(f"  {title}")
            if summary:
                print(f"  Topik: {summary}")


def _cmd_list(args: argparse.Namespace) -> int:
    manifest = load_manifest(local_repo=args.lokal)
    weeks = manifest.get("weeks") or []
    challenges = manifest.get("challenges") or []
    print_logo(f"Codero Python v{__version__} — Daftar Misi")
    print("=" * 56)
    print(f"  🐍 {manifest.get('curriculum', 'Codero Python')} ({get_repo_slug()})")
    print("=" * 56)
    if not weeks and not challenges:
        print("Belum ada week atau challenge yang dipublikasikan.")
        return 0
    if weeks:
        print("\n📅 MINGGUAN")
        _print_material_items(weeks, "Belum ada week yang dipublikasikan.", "DIBUKA")
    if challenges:
        print("\n⚔️  CHALLENGE")
        _print_material_items(challenges, "Belum ada challenge.", "DIBUKA")
    print("\nCara ambil misi:")
    print("  codero ambil week1")
    print("  codero ambil duel_monster")
    print("  codero ambil week1 --buka   (langsung buka di VS Code)")
    print("  codero ambil week1 --kode KODE   (buka paksa jika punya kode dari guru)")
    return 0


def _cmd_ambil(args: argparse.Namespace) -> int:
    local_dir = get_local_repo_dir(args.lokal)
    if local_dir is not None:
        manifest = load_manifest(local_repo=local_dir)
        kind, entry = resolve_entry(manifest, args.week)
        print(f"⏳ Mengambil {entry.get('title', entry.get('id'))}...")
        target_dir, files = fetch_week_local(
            entry,
            dest_parent=Path.cwd(),
            dest_name=args.ke,
            overwrite=args.ulang,
            local_repo=local_dir,
            kind=kind,
        )
    else:
        print("⏳ Menghubungi server Codero...")
        target_dir, files, entry = fetch_week_remote(
            args.week,
            kode=args.kode,
            dest_parent=Path.cwd(),
            dest_name=args.ke,
            overwrite=args.ulang,
        )

    print(f"\n✅ Berhasil! Folder siap dipakai: {target_dir}")
    print(f"📚 {entry.get('title', entry.get('id'))}")
    print("📄 File yang diunduh:")
    for f in files:
        print(f"   • {f}")

    print("\nLangkah berikutnya:")
    print(f"  cd {target_dir.name}")
    print("  codero cek")
    if args.buka:
        _open_folder(target_dir)
    return 0


def _cmd_cek(args: argparse.Namespace) -> int:
    folder = Path(args.folder).expanduser() if args.folder else Path.cwd()
    if not folder.is_dir():
        print(f"❌ Folder tidak ditemukan: {folder}", file=sys.stderr)
        return 1
    checker_id, results = check_week_folder(folder)
    print_logo(f"Codero Python v{__version__} — Cek Progres Misi")
    print(format_check_report(folder.resolve(), checker_id, results))
    main_results = [r for r in results if not r.is_bonus]
    if main_results and all(r.passed for r in main_results):
        return 0
    return 1 if results else 0


def _cmd_buka(args: argparse.Namespace) -> int:
    folder = Path(args.folder).expanduser() if args.folder else Path.cwd()
    if not folder.is_dir():
        print(f"❌ Folder tidak ditemukan: {folder}", file=sys.stderr)
        return 1
    _open_folder(folder)
    return 0


def _get_admin_password() -> str:
    password = os.environ.get("CODERO_ADMIN_PASSWORD", "").strip()
    if password:
        return password
    if sys.stdin.isatty():
        try:
            password = getpass.getpass("🔑 Password admin: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nDibatalkan.", file=sys.stderr)
            return ""
        if password:
            return password
    print(
        "❌ Password admin belum diisi.\n"
        "Set environment variable CODERO_ADMIN_PASSWORD atau masukkan saat diminta.",
        file=sys.stderr,
    )
    return ""


def _cmd_admin_buka(args: argparse.Namespace) -> int:
    password = _get_admin_password()
    if not password:
        return 1
    print(f"⏳ Membuka {args.week} lewat server Codero...")
    data = admin_week_action("buka", args.week, password, durasi=args.durasi)
    print(f"✅ {data.get('message', 'Week dibuka.')}")
    return 0


def _cmd_admin_tutup(args: argparse.Namespace) -> int:
    password = _get_admin_password()
    if not password:
        return 1
    print(f"⏳ Menutup {args.week} lewat server Codero...")
    data = admin_week_action("tutup", args.week, password)
    print(f"✅ {data.get('message', 'Week ditutup.')}")
    return 0


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Harus berupa angka bulat (menit).") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("Harus lebih dari 0 menit.")
    return number


def _cmd_update(_: argparse.Namespace) -> int:
    url = get_pip_upgrade_url()
    print_logo(f"Codero Python v{__version__} — Update CLI")
    print(f"🔄 Memperbarui codero-cli dari {url}...")
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--upgrade",
            "--force-reinstall",
            "--no-cache-dir",
            url,
        ]
    )
    if proc.returncode == 0:
        print("✅ codero-cli sudah versi terbaru!")
    return proc.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codero",
        description="CLI Kurikulum Python Codero — ambil misi mingguan & cek progres!",
    )
    parser.add_argument("--version", action="version", version=f"codero {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser(
        "list", aliases=["daftar"], help="Lihat daftar week & challenge yang tersedia"
    )
    p_list.add_argument("--lokal", default=None, help="Path folder repo lokal (untuk uji guru)")
    p_list.set_defaults(func=_cmd_list)

    p_ambil = sub.add_parser(
        "ambil", aliases=["get"], help="Unduh materi week/challenge ke folder saat ini"
    )
    p_ambil.add_argument(
        "week",
        help="ID atau nomor week/challenge (contoh: week1, 1, duel_monster)",
    )
    p_ambil.add_argument("--ke", default=None, help="Nama folder tujuan khusus")
    p_ambil.add_argument("--ulang", action="store_true", help="Timpa folder jika sudah ada")
    p_ambil.add_argument("--buka", action="store_true", help="Langsung buka folder di VS Code / Explorer")
    p_ambil.add_argument("--kode", default=None, help="Kode buka paksa dari guru (jika terkunci)")
    p_ambil.add_argument("--lokal", default=None, help="Path folder repo lokal (untuk uji guru)")
    p_ambil.set_defaults(func=_cmd_ambil)

    p_cek = sub.add_parser("cek", aliases=["check"], help="Cek progres misi di folder saat ini")
    p_cek.add_argument("folder", nargs="?", default=None, help="Folder misi (default: folder saat ini)")
    p_cek.set_defaults(func=_cmd_cek)

    p_buka = sub.add_parser("buka", aliases=["open"], help="Buka folder di VS Code / Explorer")
    p_buka.add_argument("folder", nargs="?", default=None, help="Folder target (default: folder saat ini)")
    p_buka.set_defaults(func=_cmd_buka)

    p_admin = sub.add_parser(
        "admin", help="Perintah guru: buka/tutup week atau challenge dari jarak jauh (perlu password admin)"
    )
    admin_sub = p_admin.add_subparsers(dest="admin_action", required=True)

    p_admin_buka = admin_sub.add_parser("buka", aliases=["open"], help="Buka week/challenge")
    p_admin_buka.add_argument("week", help="ID atau nomor week/challenge (contoh: week1, duel_monster)")
    p_admin_buka.add_argument(
        "--durasi",
        type=_positive_int,
        default=None,
        metavar="MENIT",
        help="Tutup otomatis setelah N menit (opsional)",
    )
    p_admin_buka.set_defaults(func=_cmd_admin_buka)

    p_admin_tutup = admin_sub.add_parser("tutup", aliases=["close"], help="Tutup week/challenge")
    p_admin_tutup.add_argument("week", help="ID atau nomor week/challenge (contoh: week1, duel_monster)")
    p_admin_tutup.set_defaults(func=_cmd_admin_tutup)

    p_upd = sub.add_parser("update", help="Perbarui codero-cli ke versi terbaru")
    p_upd.set_defaults(func=_cmd_update)

    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except CoderoFetchError as exc:
        print(f"\n❌ {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nDibatalkan.", file=sys.stderr)
        return 130
