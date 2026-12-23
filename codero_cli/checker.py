"""Auto-checker ramah murid untuk misi kurikulum Codero Python."""

from __future__ import annotations

import ast
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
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


# ---------------------------------------------------------------------------
# Challenge: Duel Monster
# ---------------------------------------------------------------------------

_DUEL_SCRIPT = "duel_monster_latihan.py"
_DUEL_ANIMASI = "animasi.py"

_DUEL_STUB_ANIMASI = '''"""Stub animasi cepat untuk auto-checker Duel Monster."""
calls = []


def _record(name):
    def _fn(*args, **kwargs):
        calls.append([name, list(args)])
    return _fn


gambar = _record("gambar")
serang = _record("serang")
bertahan = _record("bertahan")
ramuan = _record("ramuan")
jurus = _record("jurus")
naga_serang = _record("naga_serang")
akhir = _record("akhir")
'''

_DUEL_RUNNER = r'''import builtins
import io
import json
import random
import sys
from contextlib import redirect_stdout

script_path = sys.argv[1]
scenario_path = sys.argv[2]
result_path = sys.argv[3]

with open(scenario_path, "r", encoding="utf-8") as fh:
    scenario = json.load(fh)

class StopSimulation(BaseException):
    pass

_orig_input = builtins.input
_inputs = iter(scenario.get("inputs") or [])

def fake_input(prompt=""):
    if prompt:
        print(prompt, end="")
    try:
        return next(_inputs)
    except StopIteration:
        raise StopSimulation()

_rolls = list(scenario.get("rolls") or [])
_default_roll = scenario.get("default_roll", 0)

def fake_randint(a, b):
    if _rolls:
        return _rolls.pop(0)
    return _default_roll

random.randint = fake_randint

captured = io.StringIO()
status = "ok"
exc_type = ""
exc_msg = ""
ns = {"__name__": "__main__", "__file__": script_path}

try:
    with open(script_path, "r", encoding="utf-8") as fh:
        source = fh.read()
    code = compile(source, script_path, "exec")
    builtins.input = fake_input
    with redirect_stdout(captured):
        exec(code, ns)
except StopSimulation:
    status = "input_exhausted"
except BaseException as exc:
    status = "error"
    exc_type = type(exc).__name__
    exc_msg = str(exc)
finally:
    builtins.input = _orig_input

anim_mod = sys.modules.get("animasi")
anim_calls = getattr(anim_mod, "calls", []) if anim_mod is not None else []

globals_out = {}
for key in ("nama", "hp_pahlawan", "hp_monster", "ramuan", "energi"):
    if key in ns:
        value = ns[key]
        if isinstance(value, (int, float, str, bool)) or value is None:
            globals_out[key] = value
        else:
            globals_out[key] = repr(value)

result = {
    "status": status,
    "exc_type": exc_type,
    "exc_msg": exc_msg,
    "stdout": captured.getvalue(),
    "calls": anim_calls,
    "globals": globals_out,
}
with open(result_path, "w", encoding="utf-8") as fh:
    json.dump(result, fh, ensure_ascii=False)
'''

_DUEL_HP_RE = re.compile(r"HP (?!Naga:)[^\n:]+:\s*(-?\d+)")


def _duel_hp_values(stdout: str) -> list[int]:
    return [int(value) for value in _DUEL_HP_RE.findall(stdout)]


def _duel_call_count(calls: list, name: str) -> int:
    return sum(1 for call in calls if isinstance(call, list) and call and call[0] == name)


def _duel_akhir_calls(calls: list) -> list:
    args: list = []
    for call in calls:
        if isinstance(call, list) and len(call) >= 2 and call[0] == "akhir":
            call_args = call[1] if isinstance(call[1], list) else []
            args.append(call_args[0] if call_args else None)
    return args


def _run_duel_scenario(folder: Path, scenario: dict, timeout: int = 8) -> dict:
    with tempfile.TemporaryDirectory(prefix="codero-duel-") as tmp_name:
        tmp = Path(tmp_name)
        for item in folder.glob("*.py"):
            if item.is_file() and item.name not in {_DUEL_SCRIPT, _DUEL_ANIMASI}:
                try:
                    (tmp / item.name).write_bytes(item.read_bytes())
                except OSError:
                    pass
        try:
            (tmp / _DUEL_SCRIPT).write_bytes((folder / _DUEL_SCRIPT).read_bytes())
        except OSError as exc:
            return {
                "status": "error",
                "exc_type": "FileError",
                "exc_msg": f"Tidak bisa membaca {_DUEL_SCRIPT}: {exc}",
                "stdout": "",
                "calls": [],
                "globals": {},
            }
        (tmp / _DUEL_ANIMASI).write_text(_DUEL_STUB_ANIMASI, encoding="utf-8")
        runner = tmp / "_duel_runner.py"
        runner.write_text(_DUEL_RUNNER, encoding="utf-8")
        scenario_path = tmp / "_scenario.json"
        scenario_path.write_text(json.dumps(scenario), encoding="utf-8")
        result_path = tmp / "_result.json"

        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(runner),
                    str(tmp / _DUEL_SCRIPT),
                    str(scenario_path),
                    str(result_path),
                ],
                cwd=str(tmp),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "exc_type": "",
                "exc_msg": "Program berjalan terlalu lama (mungkin ada loop yang tidak berhenti).",
                "stdout": "",
                "calls": [],
                "globals": {},
            }
        except Exception as exc:
            return {
                "status": "error",
                "exc_type": type(exc).__name__,
                "exc_msg": f"Gagal menjalankan program: {exc}",
                "stdout": "",
                "calls": [],
                "globals": {},
            }

        if not result_path.is_file():
            detail = (proc.stderr or proc.stdout or "").strip().splitlines()
            last = detail[-1] if detail else f"exit code {proc.returncode}"
            return {
                "status": "error",
                "exc_type": "RunnerError",
                "exc_msg": f"Program tidak bisa dijalankan: {last}",
                "stdout": "",
                "calls": [],
                "globals": {},
            }
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return {
                "status": "error",
                "exc_type": "ResultError",
                "exc_msg": f"Gagal membaca hasil simulasi: {exc}",
                "stdout": "",
                "calls": [],
                "globals": {},
            }
        if not isinstance(result, dict):
            return {
                "status": "error",
                "exc_type": "ResultError",
                "exc_msg": "Hasil simulasi tidak valid.",
                "stdout": "",
                "calls": [],
                "globals": {},
            }
        return result


def _duel_runtime_hint(result: dict) -> str:
    exc_type = str(result.get("exc_type", ""))
    exc_msg = str(result.get("exc_msg", ""))
    low = exc_msg.lower()
    if exc_type == "TypeError" and "concatenate" in low:
        return (
            "Teks tidak bisa digabung langsung dengan angka. "
            "Cek baris print HP pahlawan dan ubah angkanya dengan str(hp_pahlawan)."
        )
    if exc_type == "NameError" and "damage_monter" in exc_msg:
        return (
            "Ada nama variabel yang salah ketik: damage_monter. "
            "Samakan dengan variabel yang dibuat di atasnya, yaitu damage_monster."
        )
    if result.get("status") == "timeout":
        return exc_msg or "Program berjalan terlalu lama (mungkin ada loop yang tidak berhenti)."
    detail = f"{exc_type}: {exc_msg}".strip(": ")
    return f"Program error saat dijalankan ({detail}). Baca pesan error dan perbaiki dulu."


def _duel_while_uses_or(tree: ast.Module) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.While):
            for child in ast.walk(node.test):
                if isinstance(child, ast.BoolOp) and isinstance(child.op, ast.Or):
                    return True
    return False


def _duel_while_uses_and_both(tree: ast.Module) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.While):
            names = {
                child.id
                for child in ast.walk(node.test)
                if isinstance(child, ast.Name)
            }
            if (
                {"hp_pahlawan", "hp_monster"} <= names
                and isinstance(node.test, ast.BoolOp)
                and isinstance(node.test.op, ast.And)
            ):
                return True
    return False


def _check_duel_misi_1(folder: Path) -> MissionResult:
    fname = _DUEL_SCRIPT
    title = "Misi 1: Perbaiki 6 Bug"
    path = folder / fname
    if not path.is_file():
        return MissionResult(fname, title, False, hint=f"File {fname} tidak ditemukan.")
    if not (folder / _DUEL_ANIMASI).is_file():
        return MissionResult(
            fname, title, False,
            hint=f"File {_DUEL_ANIMASI} tidak ditemukan. Pastikan file animasi ada satu folder dengan game.",
        )

    tree, _, err = _parse_ast(path)
    if tree is None:
        low_err = err.lower()
        if "expected ':'" in low_err:
            hint = (
                err + "\nPeriksa baris yang disebut: sepertinya ada tanda ':' "
                "yang kurang di akhir baris if/elif/else/while."
            )
        elif "unexpected indent" in low_err or "unindent" in low_err:
            hint = (
                err + "\nPeriksa indentasi (spasi) baris tersebut. "
                "Sejajarkan dengan baris di atasnya."
            )
        else:
            hint = err
        return MissionResult(fname, title, False, hint=hint)

    scenario = {
        "inputs": ["Budi", "1", "1", "1", "1", "1"],
        "rolls": [20, 0, 20, 0, 20, 0, 20, 0, 20, 0],
        "default_roll": 0,
    }
    result = _run_duel_scenario(folder, scenario)
    status = result.get("status")
    globals_out = result.get("globals") or {}
    stdout = str(result.get("stdout", ""))

    if status == "error":
        return MissionResult(fname, title, False, hint=_duel_runtime_hint(result))

    hp_monster = globals_out.get("hp_monster")
    hp_pahlawan = globals_out.get("hp_pahlawan")
    naga_values = [
        int(value)
        for value in re.findall(r"HP Naga:\s*(-?\d+)", stdout)
    ]

    if isinstance(hp_monster, (int, float)) and hp_monster > 100:
        return MissionResult(
            fname, title, False,
            hint=(
                "HP Naga malah bertambah saat diserang! "
                "Cek baris hp_monster = hp_monster + serangan, ganti tanda + menjadi -."
            ),
            output_preview=_preview(stdout),
        )

    if status == "input_exhausted":
        if (
            isinstance(hp_monster, (int, float))
            and hp_monster <= 0
        ):
            return MissionResult(
                fname, title, False,
                hint=(
                    "Game tidak berhenti walau HP Naga sudah 0 atau minus. "
                    "Loop while masih memakai 'or'; ganti menjadi 'and'."
                ),
                output_preview=_preview(stdout),
            )
        if naga_values and any(
            naga_values[i] > naga_values[i - 1] for i in range(1, len(naga_values))
        ):
            return MissionResult(
                fname, title, False,
                hint=(
                    "HP Naga malah bertambah saat diserang! "
                    "Cek baris hp_monster = hp_monster + serangan, ganti tanda + menjadi -."
                ),
                output_preview=_preview(stdout),
            )
        return MissionResult(
            fname, title, False,
            hint=(
                "Permainan tidak berhenti saat seharusnya selesai. "
                "Cek kondisi while: HP pahlawan > 0 and HP monster > 0."
            ),
            output_preview=_preview(stdout),
        )

    if status != "ok":
        return MissionResult(fname, title, False, hint=_duel_runtime_hint(result))

    if not isinstance(hp_monster, (int, float)) or hp_monster > 0:
        if naga_values and any(
            naga_values[i] > naga_values[i - 1] for i in range(1, len(naga_values))
        ):
            hint = (
                "HP Naga malah bertambah saat diserang! "
                "Cek baris hp_monster = hp_monster + serangan, ganti + menjadi -."
            )
        else:
            hint = (
                "Naga belum kalah setelah 5 serangan. "
                "Pastikan serangan mengurangi HP Naga (hp_monster - serangan)."
            )
        return MissionResult(fname, title, False, hint=hint, output_preview=_preview(stdout))

    if not isinstance(hp_pahlawan, (int, float)) or hp_pahlawan <= 0:
        return MissionResult(
            fname, title, False,
            hint="Pahlawan seharusnya masih hidup di akhir simulasi. Periksa lagi perubahan HP.",
            output_preview=_preview(stdout),
        )

    if _duel_while_uses_or(tree):
        return MissionResult(
            fname, title, False,
            hint=(
                "Game masih memakai 'or' pada kondisi while. "
                "Ganti menjadi 'and' (hp_pahlawan > 0 and hp_monster > 0) "
                "agar loop berhenti saat HP Naga atau HP pahlawan habis; "
                "tidak perlu menambah 'break'."
            ),
            output_preview=_preview(stdout),
        )

    lose_scenario = {
        "inputs": ["Budi"] + ["2"] * 26,
        "default_roll": 10,
    }
    lose_result = _run_duel_scenario(folder, lose_scenario)
    lose_status = lose_result.get("status")
    lose_stdout = str(lose_result.get("stdout", ""))
    if lose_status in {"input_exhausted", "timeout"}:
        return MissionResult(
            fname, title, False,
            hint=(
                "Saat HP pahlawan habis, game tidak berhenti. "
                "Pastikan kondisi while memakai 'and' "
                "(hp_pahlawan > 0 and hp_monster > 0), tanpa mengandalkan 'break' tambahan."
            ),
            output_preview=_preview(lose_stdout),
        )
    if lose_status == "error":
        return MissionResult(fname, title, False, hint=_duel_runtime_hint(lose_result))
    if lose_status != "ok":
        return MissionResult(
            fname, title, False,
            hint="Game berhenti dengan tidak normal saat HP pahlawan habis.",
            output_preview=_preview(lose_stdout),
        )
    lose_hp = (lose_result.get("globals") or {}).get("hp_pahlawan")
    if not isinstance(lose_hp, (int, float)) or lose_hp > 0:
        return MissionResult(
            fname, title, False,
            hint=(
                "Saat Naga menyerang, HP pahlawan harus berkurang sampai bisa habis. "
                "Cek baris hp_pahlawan = hp_pahlawan - damage_monster."
            ),
            output_preview=_preview(lose_stdout),
        )

    if not _duel_while_uses_and_both(tree):
        return MissionResult(
            fname, title, False,
            hint=(
                "Kondisi while harus menggabungkan hp_pahlawan > 0 dan "
                "hp_monster > 0 dengan 'and'. Jangan hanya mengandalkan "
                "'break' tambahan agar game berhenti."
            ),
            output_preview=_preview(stdout),
        )

    return MissionResult(
        fname, title, True,
        badge="🏅 6 Bug Berhasil Diperbaiki!",
        output_preview=_preview(stdout),
    )


def _duel_error_guard(result: dict) -> str | None:
    status = result.get("status")
    if status == "error":
        return _duel_runtime_hint(result)
    if status == "timeout":
        return _duel_runtime_hint(result)
    return None


def _duel_todo_precheck(folder: Path, title: str) -> MissionResult | None:
    path = folder / _DUEL_SCRIPT
    if not path.is_file():
        return MissionResult(
            _DUEL_SCRIPT, title, False, hint=f"File {_DUEL_SCRIPT} tidak ditemukan."
        )
    tree, _, _ = _parse_ast(path)
    if tree is None:
        return MissionResult(
            _DUEL_SCRIPT, title, False,
            hint=(
                "Perbaiki dulu error sintaks di Misi 1, lalu jalankan "
                "'codero cek' lagi untuk mengecek TODO ini."
            ),
        )
    if not (folder / _DUEL_ANIMASI).is_file():
        return MissionResult(
            _DUEL_SCRIPT, title, False,
            hint=(
                f"File {_DUEL_ANIMASI} tidak ditemukan. Pastikan file animasi "
                "ada satu folder dengan game."
            ),
        )
    return None


def _check_duel_todo_1_ramuan(folder: Path) -> MissionResult:
    fname = _DUEL_SCRIPT
    title = "Misi 2: Lengkapi TODO — Ramuan"
    precheck = _duel_todo_precheck(folder, title)
    if precheck is not None:
        return precheck

    ramuan_scenario = {
        "inputs": ["Budi", "1", "1", "3", "3", "3", "3"],
        "rolls": [20, 18, 20, 18, 0, 0, 0, 18],
        "default_roll": 0,
    }
    ramuan_result = _run_duel_scenario(folder, ramuan_scenario)
    guard = _duel_error_guard(ramuan_result)
    if guard:
        return MissionResult(fname, title, False, hint=guard)

    ramuan_stdout = str(ramuan_result.get("stdout", ""))
    ramuan_globals = ramuan_result.get("globals") or {}
    ramuan_calls = ramuan_result.get("calls") or []
    hp_values = _duel_hp_values(ramuan_stdout)
    ramuan_left = ramuan_globals.get("ramuan")

    if any(value > 100 for value in hp_values) or (
        isinstance(ramuan_globals.get("hp_pahlawan"), (int, float))
        and ramuan_globals["hp_pahlawan"] > 100
    ):
        return MissionResult(
            fname, title, False,
            hint=(
                "HP pahlawan tidak boleh lebih dari 100. "
                "Batasi penambahan ramuan dengan min(hp_pahlawan + 25, 100)."
            ),
            output_preview=_preview(ramuan_stdout),
        )
    if 89 not in hp_values:
        return MissionResult(
            fname, title, False,
            hint=(
                "Saat ramuan dipakai, HP pahlawan harus bertambah 25 "
                "(dan ramuan berkurang 1). Cek cabang pilihan \"3\"."
            ),
            output_preview=_preview(ramuan_stdout),
        )
    if ramuan_left != 0:
        return MissionResult(
            fname, title, False,
            hint=(
                "Setiap kali diminum, ramuan harus berkurang 1. "
                "Awalnya 3, setelah dipakai 3 kali harusnya habis (0)."
            ),
            output_preview=_preview(ramuan_stdout),
        )
    if _duel_call_count(ramuan_calls, "ramuan") < 3:
        return MissionResult(
            fname, title, False,
            hint="Panggil animasi.ramuan(...) saat ramuan berhasil diminum.",
            output_preview=_preview(ramuan_stdout),
        )
    if not hp_values or hp_values[-1] != 100:
        return MissionResult(
            fname, title, False,
            hint=(
                "Kalau ramuan sudah habis, beri pesan lalu tulis "
                "continue agar Naga tidak menyerang."
            ),
            output_preview=_preview(ramuan_stdout),
        )

    return MissionResult(
        fname, title, True,
        badge="🏅 TODO 1 (Ramuan) Selesai!",
        output_preview=_preview(ramuan_stdout),
    )


def _check_duel_todo_2_jurus(folder: Path) -> MissionResult:
    fname = _DUEL_SCRIPT
    title = "Misi 2: Lengkapi TODO — Jurus Spesial"
    precheck = _duel_todo_precheck(folder, title)
    if precheck is not None:
        return precheck

    jurus_scenario = {
        "inputs": ["Budi", "2", "2", "4", "4"],
        "rolls": [0, 0, 0, 18],
        "default_roll": 0,
    }
    jurus_result = _run_duel_scenario(folder, jurus_scenario)
    guard = _duel_error_guard(jurus_result)
    if guard:
        return MissionResult(fname, title, False, hint=guard)

    jurus_stdout = str(jurus_result.get("stdout", ""))
    jurus_globals = jurus_result.get("globals") or {}
    jurus_calls = jurus_result.get("calls") or []
    energi_left = jurus_globals.get("energi")
    hp_monster_left = jurus_globals.get("hp_monster")
    hp_pahlawan_left = jurus_globals.get("hp_pahlawan")

    if hp_monster_left == 65 and energi_left == 0 and hp_pahlawan_left == 82:
        return MissionResult(
            fname, title, False,
            hint=(
                "Kalau energi kurang dari 2, beri pesan lalu "
                "tulis continue agar Naga tidak menyerang."
            ),
            output_preview=_preview(jurus_stdout),
        )
    if not (isinstance(hp_monster_left, (int, float)) and hp_monster_left == 65):
        if hp_monster_left == 30 and energi_left == 2:
            hint = (
                "Setelah dipakai, energi harus berkurang 2. "
                "Pastikan baris energi = energi - 2 ada di dalam cabang energi >= 2."
            )
        else:
            hint = (
                "Jurus Spesial butuh minimal 2 energi (energi >= 2), "
                "kurangi energi 2, lalu kurangi HP Naga 35. "
                "Kalau energi kurang, beri pesan lalu tulis continue."
            )
        return MissionResult(
            fname, title, False,
            hint=hint,
            output_preview=_preview(jurus_stdout),
        )
    if energi_left != 0:
        return MissionResult(
            fname, title, False,
            hint=(
                "Kurangi energi sebanyak 2 setiap kali jurus dipakai "
                "(energi = energi - 2)."
            ),
            output_preview=_preview(jurus_stdout),
        )
    if hp_pahlawan_left != 100:
        return MissionResult(
            fname, title, False,
            hint=(
                "Kalau energi kurang dari 2, beri pesan lalu "
                "tulis continue agar Naga tidak menyerang."
            ),
            output_preview=_preview(jurus_stdout),
        )
    if _duel_call_count(jurus_calls, "jurus") < 1:
        return MissionResult(
            fname, title, False,
            hint="Panggil animasi.jurus(...) saat jurus berhasil.",
            output_preview=_preview(jurus_stdout),
        )

    return MissionResult(
        fname, title, True,
        badge="🏅 TODO 2 (Jurus Spesial) Selesai!",
        output_preview=_preview(jurus_stdout),
    )


def _check_duel_todo_3_penutup(folder: Path) -> MissionResult:
    fname = _DUEL_SCRIPT
    title = "Misi 2: Lengkapi TODO — Penutup Menang/Kalah"
    precheck = _duel_todo_precheck(folder, title)
    if precheck is not None:
        return precheck

    missing: list[str] = []

    win_scenario = {
        "inputs": ["Budi"] + ["1"] * 6,
        "default_roll": 18,
    }
    win_result = _run_duel_scenario(folder, win_scenario)
    guard = _duel_error_guard(win_result)
    if guard:
        return MissionResult(fname, title, False, hint=guard)
    win_stdout = str(win_result.get("stdout", ""))
    win_calls = win_result.get("calls") or []
    if win_result.get("status") != "ok":
        missing.append(
            "saat Naga kalah, game belum berhenti (cek kondisi while: gunakan 'and')"
        )
    else:
        if "menang" not in win_stdout.lower():
            missing.append(
                "pesan MENANG belum tampil saat HP pahlawan masih ada"
            )
        win_akhir = _duel_akhir_calls(win_calls)
        if not any(
            arg is True or arg == 1
            for arg in win_akhir
            if isinstance(arg, (bool, int))
        ):
            missing.append("animasi.akhir(True) belum dipanggil saat menang")

    lose_scenario = {
        "inputs": ["Budi"] + ["2"] * 12,
        "default_roll": 18,
    }
    lose_result = _run_duel_scenario(folder, lose_scenario)
    guard = _duel_error_guard(lose_result)
    if guard:
        return MissionResult(fname, title, False, hint=guard)
    lose_stdout = str(lose_result.get("stdout", ""))
    lose_calls = lose_result.get("calls") or []
    if lose_result.get("status") != "ok":
        missing.append(
            "saat HP pahlawan habis, game belum berhenti (cek kondisi while: gunakan 'and')"
        )
    else:
        if "kalah" not in lose_stdout.lower():
            missing.append(
                "pesan KALAH belum tampil saat HP pahlawan habis"
            )
        lose_akhir = _duel_akhir_calls(lose_calls)
        if not any(
            arg is False or arg == 0
            for arg in lose_akhir
            if isinstance(arg, (bool, int))
        ):
            missing.append("animasi.akhir(False) belum dipanggil saat kalah")

    if missing:
        bullets = "\n".join(f"• {item}" for item in missing)
        return MissionResult(
            fname, title, False,
            hint=(
                "TODO 3 belum lengkap. Yang masih kurang:\n"
                f"{bullets}\n"
                "Contoh: if hp_pahlawan > 0: animasi.akhir(True); "
                "print(\"MENANG! ...\") else: animasi.akhir(False); print(\"KALAH...\")"
            ),
            output_preview=_preview(win_stdout),
        )

    return MissionResult(
        fname, title, True,
        badge="🏅 TODO 3 (Penutup) Selesai!",
        output_preview=_preview(win_stdout),
    )


CHECKER_SUITES: dict[str, list[Callable[[Path], MissionResult]]] = {
    "week1_emoji": [
        _check_misi_1,
        _check_misi_2,
        _check_misi_3,
        _check_misi_4,
        _check_misi_5_bonus,
    ],
    "duel_monster": [
        _check_duel_misi_1,
        _check_duel_todo_1_ramuan,
        _check_duel_todo_2_jurus,
        _check_duel_todo_3_penutup,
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
    if (folder / _DUEL_SCRIPT).is_file():
        return "duel_monster"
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
                hint_lines = r.hint.splitlines() or [""]
                lines.append(f"   💡 {hint_lines[0]}")
                for extra in hint_lines[1:]:
                    lines.append(f"      {extra}")
            if r.output_preview:
                lines.append(f"   Output saat ini: {r.output_preview}")

    lines.append("\n" + "-" * 56)
    if main_results:
        lines.append(f"Progres Misi Utama: {passed_main}/{len(main_results)} selesai")
        remaining = [r for r in main_results if not r.passed]
        if not remaining:
            if checker_id == "duel_monster":
                lines.append("🐉 Duel Monster Ditaklukkan!")
            lines.append("🎉 MANTAP! Semua misi utama selesai! Tunjukkan ke gurumu ya!")
        elif len(remaining) == 1:
            lines.append(f"🔥 Hampir benar! Tinggal 1 bagian lagi: {remaining[0].title}")
            lines.append("Baca hint 💡 di atas, perbaiki, lalu jalankan 'codero cek' lagi.")
        else:
            lines.append("Belum selesai. Bagian yang masih kurang:")
            for r in remaining:
                lines.append(f"  ⬜ {r.title}")
            lines.append("Baca hint 💡 di atas, perbaiki, lalu jalankan 'codero cek' lagi.")
    if bonus_results and all(r.passed for r in bonus_results):
        lines.append("🏆 Bonus ekstra juga berhasil diselesaikan!")
    lines.append("-" * 56)
    return "\n".join(lines)
