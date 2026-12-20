"""Auto-checker ramah murid untuk misi kurikulum Codero Python."""

from __future__ import annotations

import ast
import datetime
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .config import MARKER_FILENAME

WORLD_EMOJIS = ("🌍", "🌎", "🌏")


@dataclass
class MissionResult:
    filename: str
    title: str
    passed: bool
    is_bonus: bool = False
    badge: str = ""
    hint: str = ""
    output_preview: str = ""


def _parse_ast(path: Path) -> tuple[ast.Module | None, str, str]:
    try:
        src = path.read_text(encoding="utf-8")
    except Exception as exc:
        return None, "", f"Tidak bisa membaca file: {exc}"
    try:
        tree = ast.parse(src, filename=path.name)
    except SyntaxError as exc:
        return (
            None,
            src,
            f"Ada kesalahan sintaks di baris {exc.lineno}: {exc.msg}",
        )
    return tree, src, ""


def _run_script(path: Path, stdin_text: str = "", timeout: int = 5) -> tuple[int, str, str, str]:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        proc = subprocess.run(
            [sys.executable, str(path)],
            input=stdin_text,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=timeout,
            cwd=str(path.parent),
            env=env,
        )
        return proc.returncode, proc.stdout or "", proc.stderr or "", ""
    except subprocess.TimeoutExpired:
        return -1, "", "", "Program berjalan lebih dari 5 detik (mungkin menunggu input terus)."
    except Exception as exc:
        return -1, "", "", f"Gagal menjalankan file: {exc}"


def _preview(text: str, limit: int = 160) -> str:
    compact = " | ".join(line.strip() for line in text.splitlines() if line.strip())
    if len(compact) > limit:
        return compact[: limit - 3] + "..."
    return compact


def _has_real_statements(body: list[ast.stmt]) -> bool:
    meaningful = []
    for stmt in body:
        if isinstance(stmt, ast.Pass):
            continue
        if (
            isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and isinstance(stmt.value.value, str)
        ):
            continue
        meaningful.append(stmt)
    return bool(meaningful)


def _find_function(tree: ast.Module, name: str) -> ast.FunctionDef | None:
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    return None


def _check_misi_1(folder: Path) -> MissionResult:
    fname = "01_misi_salam_emoji.py"
    title = "Misi 1: Salam Emoji"
    path = folder / fname
    if not path.is_file():
        return MissionResult(fname, title, False, hint=f"File {fname} tidak ditemukan.")

    tree, _, err = _parse_ast(path)
    if tree is None:
        return MissionResult(fname, title, False, hint=err)

    code, stdout, stderr, run_err = _run_script(path)
    if run_err:
        return MissionResult(fname, title, False, hint=run_err)
    if code != 0:
        last_err = (stderr.strip().splitlines() or ["Error saat dijalankan"])[-1]
        return MissionResult(fname, title, False, hint=f"Program error: {last_err}")

    lines = [ln.strip() for ln in stdout.splitlines() if ln.strip()]
    low = stdout.lower()
    has_halo = "halo" in low
    has_world = any(em in stdout for em in WORLD_EMOJIS)
    has_two_lines = len(lines) >= 2

    if not lines:
        return MissionResult(
            fname, title, False,
            hint="Belum ada tulisan yang tampil. Tambahkan print(...) di bawah >>> TULIS DI SINI <<<.",
        )
    if not has_halo or not has_world:
        return MissionResult(
            fname, title, False,
            hint="TODO 1: tampilkan kata 'Halo' diikuti variabel {dunia} pakai print(f'Halo {dunia}').",
            output_preview=_preview(stdout),
        )
    if not has_two_lines:
        return MissionResult(
            fname, title, False,
            hint="TODO 2: tambahkan 1 print(...) lagi untuk memperkenalkan namamu & hobimu!",
            output_preview=_preview(stdout),
        )
    return MissionResult(
        fname, title, True,
        badge="🏅 Salam Emoji Dikuasai!",
        output_preview=_preview(stdout),
    )


def _check_misi_2(folder: Path) -> MissionResult:
    fname = "02_misi_kalkulator.py"
    title = "Misi 2: Kalkulator Super"
    path = folder / fname
    if not path.is_file():
        return MissionResult(fname, title, False, hint=f"File {fname} tidak ditemukan.")

    tree, src, err = _parse_ast(path)
    if tree is None:
        return MissionResult(fname, title, False, hint=err)

    code, stdout, stderr, run_err = _run_script(path)
    if run_err:
        return MissionResult(fname, title, False, hint=run_err)
    if code != 0:
        last_err = (stderr.strip().splitlines() or ["Error saat dijalankan"])[-1]
        return MissionResult(fname, title, False, hint=f"Program error: {last_err}")

    missing = []
    if "100" not in stdout:
        missing.append("hasil 25 * 4 (100)")
    if "1024" not in stdout:
        missing.append("hasil 2 ** 10 (1024)")
    if "🔥🔥🔥🔥🔥" not in stdout:
        missing.append("5 emoji 🔥")

    uses_mult = any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult) for n in ast.walk(tree))
    literal_five_fire = "🔥🔥🔥🔥🔥" in src

    if missing:
        return MissionResult(
            fname, title, False,
            hint=f"Belum tampil: {', '.join(missing)}.",
            output_preview=_preview(stdout),
        )
    if literal_five_fire or not uses_mult:
        return MissionResult(
            fname, title, False,
            hint="Jangan ketik 5 api manual ya — coba kalikan variabel api dengan angka: {api * 5}.",
            output_preview=_preview(stdout),
        )

    year_str = str(datetime.datetime.now().year)
    bonus_note = " + Bonus datetime" if year_str in stdout else ""
    return MissionResult(
        fname, title, True,
        badge=f"🏅 Kalkulator Super Dikuasai{bonus_note}!",
        output_preview=_preview(stdout),
    )


def _check_misi_3(folder: Path) -> MissionResult:
    fname = "03_misi_dadu_ajaib.py"
    title = "Misi 3: Dadu Ajaib"
    path = folder / fname
    if not path.is_file():
        return MissionResult(fname, title, False, hint=f"File {fname} tidak ditemukan.")

    tree, _, err = _parse_ast(path)
    if tree is None:
        return MissionResult(fname, title, False, hint=err)

    fn = _find_function(tree, "lempar_dadu")
    if fn is None:
        return MissionResult(fname, title, False, hint="Fungsi def lempar_dadu(): tidak ditemukan.")
    if not _has_real_statements(fn.body):
        return MissionResult(
            fname, title, False,
            hint="Isi dulu fungsi lempar_dadu() (input sisi, randint, print hasil + api) lalu hapus 'pass'.",
        )

    code, stdout, stderr, run_err = _run_script(path, stdin_text="6\n6\n6\n")
    if run_err:
        return MissionResult(fname, title, False, hint=run_err)
    if code != 0:
        last_err = (stderr.strip().splitlines() or ["Error saat dijalankan"])[-1]
        return MissionResult(fname, title, False, hint=f"Program error: {last_err}")

    if "🔥" not in stdout:
        return MissionResult(
            fname, title, False,
            hint="Belum ada emoji 🔥 di output. Pastikan lempar_dadu() dipanggil dan mencetak api * hasil!",
            output_preview=_preview(stdout),
        )
    return MissionResult(
        fname, title, True,
        badge="🏅 Pembuat Fungsi & Dadu Ajaib!",
        output_preview=_preview(stdout),
    )


def _check_misi_4(folder: Path) -> MissionResult:
    fname = "04_misi_tebak_dadu.py"
    title = "Misi 4 (Boss): Tebak Dadu"
    path = folder / fname
    if not path.is_file():
        return MissionResult(fname, title, False, hint=f"File {fname} tidak ditemukan.")

    tree, _, err = _parse_ast(path)
    if tree is None:
        return MissionResult(fname, title, False, hint=err)

    fn = _find_function(tree, "tebak_dadu")
    if fn is None:
        return MissionResult(fname, title, False, hint="Fungsi def tebak_dadu(): tidak ditemukan.")
    if not _has_real_statements(fn.body):
        return MissionResult(
            fname, title, False,
            hint="Isi dulu fungsi tebak_dadu() lalu hapus 'pass'.",
        )
    has_if = any(isinstance(n, ast.If) for n in ast.walk(fn))
    if not has_if:
        return MissionResult(
            fname, title, False,
            hint="Gunakan percabangan if / else di dalam tebak_dadu() untuk membandingkan tebakan == hasil.",
        )

    code, stdout, stderr, run_err = _run_script(path, stdin_text="3\n3\n3\n")
    if run_err:
        return MissionResult(fname, title, False, hint=run_err)
    if code != 0:
        last_err = (stderr.strip().splitlines() or ["Error saat dijalankan"])[-1]
        return MissionResult(fname, title, False, hint=f"Program error: {last_err}")

    low = stdout.lower()
    has_feedback = ("🎉" in stdout) or ("😅" in stdout) or ("selamat" in low) or ("semangat" in low)
    if not has_feedback:
        return MissionResult(
            fname, title, False,
            hint="Pastikan tebak_dadu() dipanggil dan mencetak 🎉 selamat atau 😅 semangat!",
            output_preview=_preview(stdout),
        )
    return MissionResult(
        fname, title, True,
        badge="👑 Boss Tebak Dadu Berhasil Dikalahkan!",
        output_preview=_preview(stdout),
    )


def _check_misi_5_bonus(folder: Path) -> MissionResult:
    fname = "05_tantangan_bonus.py"
    title = "Misi 5 (Bonus): Tantangan Ekstra"
    path = folder / fname
    if not path.is_file():
        return MissionResult(fname, title, False, is_bonus=True, hint="File tantangan bonus tidak ditemukan.")

    tree, _, err = _parse_ast(path)
    if tree is None:
        return MissionResult(fname, title, False, is_bonus=True, hint=err)

    # Starter file hanya punya: 1 import + 5 assign kotak emoji
    starter_names = {"dunia", "ular", "api", "bintang", "dadu"}
    extra_nodes = 0
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id in starter_names
        ):
            continue
        extra_nodes += 1

    if extra_nodes == 0:
        return MissionResult(
            fname, title, False, is_bonus=True,
            hint="Opsional: pilih salah satu tantangan A/B/C/D kalau sudah selesai misi 1–4!",
        )

    code, stdout, stderr, run_err = _run_script(path, stdin_text="5\n5\n5\n")
    if run_err:
        return MissionResult(fname, title, False, is_bonus=True, hint=run_err)
    if code != 0:
        last_err = (stderr.strip().splitlines() or ["Error saat dijalankan"])[-1]
        return MissionResult(fname, title, False, is_bonus=True, hint=f"Program error: {last_err}")

    return MissionResult(
        fname, title, True, is_bonus=True,
        badge="🏆 Penakluk Tantangan Bonus!",
        output_preview=_preview(stdout),
    )


CHECKER_SUITES: dict[str, list[Callable[[Path], MissionResult]]] = {
    "week1_emoji": [
        _check_misi_1,
        _check_misi_2,
        _check_misi_3,
        _check_misi_4,
        _check_misi_5_bonus,
    ],
}


def detect_checker_id(folder: Path) -> str:
    marker_path = folder / MARKER_FILENAME
    if marker_path.is_file():
        try:
            data = json.loads(marker_path.read_text(encoding="utf-8"))
            checker_id = str(data.get("checker", "")).strip()
            if checker_id:
                return checker_id
        except (OSError, json.JSONDecodeError):
            pass
    if (folder / "01_misi_salam_emoji.py").is_file():
        return "week1_emoji"
    return "generic_syntax"


def check_week_folder(folder: Path | None = None) -> tuple[str, list[MissionResult]]:
    target = (folder or Path.cwd()).resolve()
    checker_id = detect_checker_id(target)

    if checker_id in CHECKER_SUITES:
        results = [fn(target) for fn in CHECKER_SUITES[checker_id]]
        return checker_id, results

    # Fallback generik untuk week mendatang yang belum punya auto-checker khusus
    py_files = sorted(p for p in target.glob("*.py") if p.is_file())
    results: list[MissionResult] = []
    for p in py_files:
        tree, _, err = _parse_ast(p)
        if tree is None:
            results.append(MissionResult(p.name, p.name, False, hint=err))
        else:
            results.append(MissionResult(p.name, p.name, True, badge="✅ Sintaks valid!"))
    return checker_id, results


def format_check_report(folder: Path, checker_id: str, results: list[MissionResult]) -> str:
    lines: list[str] = []
    lines.append("=" * 56)
    lines.append(f"  🚀 CODERO CEK — {folder.name}")
    lines.append("=" * 56)

    if not results:
        lines.append("Tidak ada file Python (.py) ditemukan di folder ini.")
        lines.append("Pastikan kamu sudah masuk ke folder misi (mis. cd petualangan_emoji).")
        return "\n".join(lines)

    main_results = [r for r in results if not r.is_bonus]
    bonus_results = [r for r in results if r.is_bonus]
    passed_main = sum(1 for r in main_results if r.passed)

    for r in results:
        icon = "✅" if r.passed else ("✨" if r.is_bonus else "⬜")
        lines.append(f"\n{icon} {r.title}  ({r.filename})")
        if r.passed:
            if r.badge:
                lines.append(f"   {r.badge}")
            if r.output_preview:
                lines.append(f"   Output: {r.output_preview}")
        else:
            if r.hint:
                lines.append(f"   💡 {r.hint}")
            if r.output_preview:
                lines.append(f"   Output saat ini: {r.output_preview}")

    lines.append("\n" + "-" * 56)
    if main_results:
        lines.append(f"Progres Misi Utama: {passed_main}/{len(main_results)} selesai")
        if passed_main == len(main_results):
            lines.append("🎉 MANTAP! Semua misi utama selesai! Tunjukkan ke gurumu ya!")
        else:
            lines.append("Semangat! Selesaikan misi yang masih ⬜ lalu jalankan 'codero cek' lagi.")
    if bonus_results and all(r.passed for r in bonus_results):
        lines.append("🏆 Bonus ekstra juga berhasil diselesaikan!")
    lines.append("-" * 56)
    return "\n".join(lines)
