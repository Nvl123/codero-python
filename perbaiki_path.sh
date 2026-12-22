#!/usr/bin/env bash
# perbaiki_path.sh
# Menambahkan folder script Python (tempat pip/pip3 & codero) ke PATH untuk macOS/Linux.
# Mendukung shell zsh, bash, dan fish. Jalankan sekali, lalu buka ulang terminal.

set -euo pipefail

info() { printf '[OK] %s\n' "$1"; }
warn() { printf '[!] %s\n' "$1"; }
err() { printf '[X] %s\n' "$1" >&2; }

PYTHON_BIN=""
for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
            PYTHON_BIN="$candidate"
            break
        fi
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    err "Python 3.9+ tidak ditemukan."
    err "Download dan install dulu di: https://www.python.org/downloads/"
    exit 1
fi

CANDIDATE_DIRS=()

add_candidate() {
    local dir="$1"
    [ -n "$dir" ] || return 0
    local existing
    for existing in ${CANDIDATE_DIRS[@]+"${CANDIDATE_DIRS[@]}"}; do
        [ "$existing" = "$dir" ] && return 0
    done
    CANDIDATE_DIRS+=("$dir")
}

USER_BASE="$("$PYTHON_BIN" -m site --user-base 2>/dev/null || true)"
if [ -n "$USER_BASE" ]; then
    add_candidate "$USER_BASE/bin"
fi

PY_SCRIPTS="$("$PYTHON_BIN" -c 'import sysconfig; print(sysconfig.get_path("scripts"))' 2>/dev/null || true)"
if [ -n "$PY_SCRIPTS" ]; then
    case ":$PATH:" in
        *":$PY_SCRIPTS:"*) ;;
        *) add_candidate "$PY_SCRIPTS" ;;
    esac
fi

if [ -d "$HOME/.codero-venv/bin" ]; then
    add_candidate "$HOME/.codero-venv/bin"
fi

if [ "${#CANDIDATE_DIRS[@]}" -eq 0 ]; then
    err "Folder script Python tidak ditemukan. Coba install ulang Python dari https://www.python.org/downloads/"
    exit 1
fi

SHELL_NAME="$(basename "${SHELL:-}")"
PROFILE=""
SYNTAX="posix"

case "$SHELL_NAME" in
    zsh)
        PROFILE="$HOME/.zshrc"
        ;;
    bash)
        if [ "$(uname -s)" = "Darwin" ]; then
            PROFILE="$HOME/.bash_profile"
        else
            PROFILE="$HOME/.bashrc"
        fi
        ;;
    fish)
        PROFILE="$HOME/.config/fish/config.fish"
        SYNTAX="fish"
        ;;
    *)
        PROFILE="$HOME/.profile"
        ;;
esac

mkdir -p "$(dirname "$PROFILE")"
touch "$PROFILE"

for dir in "${CANDIDATE_DIRS[@]}"; do
    if grep -Fq "$dir" "$PROFILE" 2>/dev/null; then
        info "Sudah ada di $PROFILE: $dir"
        continue
    fi
    if [ "$SYNTAX" = "fish" ]; then
        printf 'fish_add_path "%s"\n' "$dir" >> "$PROFILE"
    else
        printf 'export PATH="%s:$PATH"\n' "$dir" >> "$PROFILE"
    fi
    info "Ditambahkan ke $PROFILE: $dir"
done

# Uji perintah di terminal ini juga (PATH proses ini saja).
for dir in "${CANDIDATE_DIRS[@]}"; do
    export PATH="$dir:$PATH"
done

echo
if command -v pip3 >/dev/null 2>&1 || command -v pip >/dev/null 2>&1; then
    info "pip siap dipakai di terminal ini."
else
    warn "pip belum terdeteksi. Coba jalankan: $PYTHON_BIN -m ensurepip --upgrade"
fi

if command -v codero >/dev/null 2>&1; then
    info "Perintah 'codero' siap dipakai di terminal ini."
    echo "     Coba: codero list"
else
    warn "Perintah 'codero' belum ada. Install dengan:"
    echo "     $PYTHON_BIN -m pip install --user https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip"
fi

echo
if [ "$SYNTAX" = "fish" ]; then
    echo "Buka ulang Terminal agar PATH permanen aktif, atau jalankan: source $PROFILE"
else
    echo "Buka ulang Terminal agar PATH permanen aktif, atau jalankan:"
    echo "     source \"$PROFILE\""
fi
