# 🐍 Codero Python — Ambil Misi Lewat Terminal

Selamat datang di kurikulum **Python Codero**! Dengan perintah **`codero`**, kamu bisa mengunduh misi mingguan dan challenge langsung ke laptopmu (Windows, macOS, atau Linux) dan mengecek hasil kodemu otomatis — tanpa perlu install Git.

> Materi diambil lewat **server Codero** (`https://codero-python.vercel.app`), jadi pastikan laptop terhubung internet saat menjalankan `codero list` atau `codero ambil`.

---

## 1. Install `codero` (Cukup Sekali Saja!)

### Syarat

- **Python 3.9 atau lebih baru** (sudah termasuk `pip`).
- Cek versi Python:
  - **Windows (CMD / PowerShell):**
    ```cmd
    python --version
    ```
  - **macOS / Linux (Terminal):**
    ```bash
    python3 --version
    ```
- **Belum punya Python? Download & install dulu:**
  - **Semua OS:** <https://www.python.org/downloads/>
  - **Windows:** <https://www.python.org/downloads/windows/> — saat install, centang **Add python.exe to PATH** di layar pertama.
  - **macOS:** <https://www.python.org/downloads/macos/> — atau lewat Homebrew: `brew install python`.
  - **Linux:** install lewat package manager distro (perintahnya ada di bagian Linux di bawah) atau dari <https://www.python.org/downloads/source/>.

### Windows (CMD / PowerShell / Terminal VS Code)

```cmd
python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
codero --version
```

Jika perintah `python` tidak dikenali, coba pakai `py`:

```cmd
py -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
py -m codero_cli --version
```

### macOS (Terminal)

Shell default macOS adalah **zsh** (`~/.zshrc`).

```bash
python3 -m pip install --user https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
```

Jika muncul `zsh: command not found: codero` setelah install, tambahkan folder script Python user ke `PATH` (langkah lengkap ada di bagian troubleshooting macOS di bawah):

```bash
SCRIPT_DIR="$(python3 -m site --user-base)/bin"
echo "export PATH=\"$SCRIPT_DIR:\$PATH\"" >> ~/.zshrc
source ~/.zshrc
codero --version
```

Jika muncul error `externally-managed-environment` (umum pada Python dari Homebrew), gunakan **virtual environment** berikut:

```bash
python3 -m venv ~/.codero-venv
~/.codero-venv/bin/python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
echo 'export PATH="$HOME/.codero-venv/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
codero --version
```

### Linux (Terminal)

Shell default di banyak distro adalah **bash** (`~/.bashrc`), tetapi bisa juga zsh atau fish — cek dengan `echo $SHELL`.

```bash
python3 -m pip install --user https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
```

- Jika muncul `codero: command not found` setelah install, tambahkan folder script user ke `PATH` sesuai shell (langkah lengkap ada di bagian troubleshooting Linux di bawah):
  ```bash
  # bash (default Ubuntu/Debian/Fedora)
  SCRIPT_DIR="$(python3 -m site --user-base)/bin"
  echo "export PATH=\"$SCRIPT_DIR:\$PATH\"" >> ~/.bashrc
  source ~/.bashrc
  codero --version
  ```
  Untuk zsh gunakan `~/.zshrc`; untuk fish gunakan `fish_add_path (python3 -m site --user-base)/bin`.
- Jika muncul error `externally-managed-environment` atau `externally managed`, gunakan virtual environment:
  ```bash
  python3 -m venv ~/.codero-venv
  ~/.codero-venv/bin/python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
  echo 'export PATH="$HOME/.codero-venv/bin:$PATH"' >> ~/.bashrc
  source ~/.bashrc
  codero --version
  ```
  Di Debian/Ubuntu, kalau `venv` belum ada: `sudo apt install python3-venv python3-pip`.

> **Catatan:** Perintah install di atas hanya perlu dilakukan **sekali di pertemuan pertama**. Untuk minggu-minggu berikutnya, kamu tidak perlu install ulang. Kalau ada versi baru, jalankan `codero update` (atau ulangi perintah install dengan `--force-reinstall`).
>
> Di semua sistem operasi, kalau perintah `codero` belum dikenali, kamu selalu bisa memakai `python -m codero_cli` (Windows) atau `python3 -m codero_cli` (macOS/Linux).

### Memasukkan `pip` ke `PATH`

`pip` sudah otomatis terpasang bersama Python. Walau perintah `pip` belum dikenali, kamu tetap bisa memakai `python -m pip` (Windows) atau `python3 -m pip` (macOS/Linux). Kalau ingin perintah `pip` / `pip3` langsung bisa dipakai, buka dropdown berikut:

<details>
<summary><b>🔧 Panduan & skrip otomatis memasukkan <code>pip</code> + <code>codero</code> ke PATH (Windows, macOS, Linux)</b></summary>

#### Otomatis (disarankan)

**Windows (CMD / PowerShell):**
```cmd
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex (irm 'https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.ps1')"
```
Script ini menambahkan folder `Scripts` Python (berisi `pip.exe` dan `codero.exe`) ke `PATH` user Windows. Setelah itu **tutup lalu buka ulang** CMD / PowerShell / VS Code.

**macOS / Linux (Terminal):**
```bash
curl -fsSL https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.sh | bash
```
Script ini otomatis:
- mendeteksi shell (`zsh`, `bash`, atau `fish`);
- menambahkan folder script Python user (`pip3` + `codero`) ke profil shell yang benar (`~/.zshrc`, `~/.bashrc`, `~/.bash_profile`, atau `config.fish`);
- menambahkan folder script Python aktif dan `~/.codero-venv/bin` jika ada.

Setelah itu buka ulang Terminal, atau jalankan perintah `source ...` yang ditampilkan skrip. Kalau sudah punya repo ini di laptop, bisa juga jalankan `bash perbaiki_path.sh`.

#### Manual — Windows

1. Cari folder `Scripts` Python (tempat `pip.exe` dan `codero.exe`):
   ```cmd
   python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
   ```
2. Tambahkan folder itu ke `PATH` user (ganti `<FOLDER_SCRIPTS>` dengan hasil langkah 1):
   ```powershell
   $scripts = "<FOLDER_SCRIPTS>"
   [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path","User") + ";$scripts", "User")
   ```
   Atau lewat GUI: **Win + R** → `rundll32.exe sysdm.cpl,EditEnvironmentVariables` → **Path** → **Edit...** → **New** → tempel folder tadi → **OK**.
3. Tutup lalu buka ulang terminal. Kalau `pip.exe` belum ada, jalankan `python -m ensurepip --upgrade` lalu ulangi install `codero`.
4. Cek:
   ```cmd
   pip --version
   codero --version
   ```

#### Manual — macOS

1. Tentukan folder script dan shell (`zsh` default macOS):
   ```bash
   echo $SHELL
   python3 -m site --user-base
   python3 -c 'import sysconfig; print(sysconfig.get_path("scripts"))'
   ```
   Folder script user ada di `<hasil user-base>/bin`; folder script Python aktif adalah hasil perintah ketiga.
2. Tambahkan ke profil shell (pilih sesuai shell):
   ```bash
   # zsh (default macOS)
   SCRIPT_DIR="$(python3 -m site --user-base)/bin"
   PY_SCRIPTS="$(python3 -c 'import sysconfig; print(sysconfig.get_path("scripts"))')"
   printf 'export PATH="%s:%s:$PATH"\n' "$SCRIPT_DIR" "$PY_SCRIPTS" >> ~/.zshrc
   source ~/.zshrc
   ```
   Untuk **bash**, ganti `~/.zshrc` menjadi `~/.bash_profile`; untuk **fish**, jalankan:
   ```fish
   fish_add_path (python3 -m site --user-base)/bin
   fish_add_path (python3 -c 'import sysconfig; print(sysconfig.get_path("scripts"))')
   ```
3. Kalau `pip3` belum ada, jalankan `python3 -m ensurepip --upgrade`.
4. Cek: `pip3 --version` dan `codero --version`.

#### Manual — Linux

1. Tentukan folder script dan shell (umumnya `bash`):
   ```bash
   echo $SHELL
   python3 -m site --user-base
   python3 -c 'import sysconfig; print(sysconfig.get_path("scripts"))'
   ```
   Folder script user biasanya `~/.local/bin`.
2. Tambahkan ke profil shell:
   ```bash
   # bash (default Ubuntu/Debian/Fedora)
   SCRIPT_DIR="$(python3 -m site --user-base)/bin"
   PY_SCRIPTS="$(python3 -c 'import sysconfig; print(sysconfig.get_path("scripts"))')"
   printf 'export PATH="%s:%s:$PATH"\n' "$SCRIPT_DIR" "$PY_SCRIPTS" >> ~/.bashrc
   source ~/.bashrc
   ```
   Untuk **zsh**, ganti `~/.bashrc` menjadi `~/.zshrc`; untuk **fish**, jalankan:
   ```fish
   fish_add_path (python3 -m site --user-base)/bin
   fish_add_path (python3 -c 'import sysconfig; print(sysconfig.get_path("scripts"))')
   ```
3. Kalau `pip3` belum ada:
   - Ubuntu/Debian: `sudo apt update && sudo apt install python3-pip python3-venv`
   - Fedora: `sudo dnf install python3-pip`
   - Atau coba: `python3 -m ensurepip --upgrade`
4. Cek: `pip3 --version` dan `codero --version`.

> Jika `python3` belum ada di macOS/Linux, lihat dropdown troubleshooting di bagian 4.

</details>

---

## 2. Perintah Mingguan & Challenge

| Perintah | Fungsi |
| --- | --- |
| `codero list` | Lihat daftar week & challenge yang tersedia beserta status `✅ DIBUKA` / `🔒 TERKUNCI` |
| `codero ambil week1` | Unduh folder misi Week 1 (`petualangan_emoji`) |
| `codero ambil duel_monster` | Unduh folder challenge Duel Monster (`duel_monster`) |
| `codero ambil week1 --buka` | Unduh lalu langsung buka di VS Code / File Explorer (Windows) / Finder (macOS) / file manager (Linux) |
| `codero ambil week1 --kode KODE` | Buka paksa week/challenge yang dikunci dengan kode dari guru |
| `codero cek` | Cek progres misi/challenge yang sedang kamu kerjakan |
| `codero buka` | Buka folder saat ini di VS Code / file manager |
| `codero update` | Perbarui `codero` ke versi terbaru |

> Jika week/challenge masih `🔒 TERKUNCI`, artinya materi itu belum dibuka oleh guru (materi baru otomatis terkunci) atau jadwalnya belum tiba. Tunggu info dari guru atau minta kode kelas. Topik materi yang terkunci disembunyikan sampai dibuka.

### Contoh Mulai Week 1

```bash
codero ambil week1 --buka
cd petualangan_emoji
codero cek
```

Kerjakan file berurutan dari `01_misi_salam_emoji.py` sampai `05_tantangan_bonus.py`, lalu jalankan `codero cek` untuk melihat lencana yang kamu dapatkan! 🏅

### Contoh Mulai Challenge Duel Monster

```bash
codero ambil duel_monster --buka
cd duel_monster
codero cek
```

Di challenge **Duel Monster** kamu memperbaiki 6 bug lalu melengkapi TODO permainan melawan Naga:

- **Misi 1:** perbaiki 6 bug di `duel_monster_latihan.py` (jalankan game, baca pesan error, cek nomor barisnya).
- **Misi 2:** lengkapi TODO ramuan, jurus spesial, dan pesan penutup menang/kalah.
- File `animasi.py` jangan diubah — biarkan satu folder dengan `duel_monster_latihan.py`.

Jalankan `codero cek` di folder `duel_monster` untuk mengecek kedua misi secara otomatis. Misi 1 juga memastikan kondisi `while` benar-benar memakai `hp_pahlawan > 0 and hp_monster > 0`, jadi menambah `break` saja tidak cukup. Setiap bagian yang belum beres akan diberi 💡 **hint spesifik**; kalau tinggal 1 bagian lagi, laporan akan menandai **🔥 Hampir benar!** beserta daftar bagian yang masih kurang. ⚔️

---

## 3. Opsi Tambahan Saat Mengambil Misi

- Simpan dengan nama folder berbeda:
  ```bash
  codero ambil week1 --ke week1_namaku
  ```
- Unduh ulang dari awal (hati-hati, isi folder lama akan ditimpa):
  ```bash
  codero ambil week1 --ulang
  ```

---

## 4. Jika Ada Kendala (Troubleshooting)

<details>
<summary><b>🪟 Windows — 'codero' is not recognized</b></summary>

Ini **bukan error kode** dan **tidak perlu environment variable khusus**. Penyebab paling umum: folder `Scripts` Python belum masuk ke `PATH` Windows, atau di laptop ada lebih dari satu versi Python.

> **Pindah/copy laptop?** Jangan menyalin folder Python/venv atau isi `PATH` dari laptop lama, karena path di dalamnya masih menunjuk nama user/lokasi laptop lama. Di laptop baru, install ulang Python + `codero` lewat `pip`, lalu jalankan skrip PATH di laptop baru itu.

**Solusi cepat (langsung jalan, tanpa setting apa pun):**
Ganti `codero` dengan `python -m codero_cli`. Hasilnya **sama persis**:
```cmd
python -m codero_cli list
python -m codero_cli ambil week1 --buka
python -m codero_cli cek
```

**Solusi permanen (cukup sekali) — pilih salah satu cara di bawah:**

<details>
<summary><b>Cara 1 (Disarankan): Otomatis — tambahkan folder Scripts (pip + codero) ke PATH</b></summary>

Jalankan **satu perintah** ini di **CMD**:

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex (irm 'https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.ps1')"
```

Atau di **PowerShell**:

```powershell
irm https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.ps1 | iex
```

Script itu akan mencari folder `Scripts` dari **semua Python yang terdeteksi** (termasuk Microsoft Store / `pip --user`), menambahkan folder yang berisi `codero.exe` ke `PATH` (tanpa duplikat), lalu mengecek apakah `pip` dan `codero` sudah bisa dipakai. Setelah itu, **tutup SEMUA jendela** CMD / PowerShell / VS Code (bukan hanya membuka tab terminal baru di VS Code yang lama), lalu coba:
```cmd
codero list
```

Jika script menampilkan `[!] codero.exe belum ditemukan`, artinya package `codero-cli` belum terpasang di Python yang terdeteksi. Install dulu dengan Python yang sama, lalu jalankan script ini lagi:
```cmd
python -m pip install --force-reinstall https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
```

> Kalau kamu sudah punya file repo ini di laptop, bisa juga jalankan langsung:
> ```powershell
> powershell -ExecutionPolicy Bypass -File .\perbaiki_path.ps1
> ```

</details>

<details>
<summary><b>Cara 2: Manual — tambahkan folder Scripts ke PATH sendiri</b></summary>

##### Opsi A — lewat PowerShell

1. Cari lokasi folder `Scripts` Python (tempat `codero.exe` terpasang):
   ```cmd
   python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
   ```
   Contoh hasil: `C:\Users\NAMA\AppData\Local\Python\pythoncore-3.14-64\Scripts`

   Mau langsung menyalin path-nya ke clipboard supaya tinggal **Ctrl+V** di Environment Variables? Jalankan:
   ```cmd
   python -c "import sysconfig; print(sysconfig.get_path('scripts'))" | clip
   ```

   Kalau ingin melihat lokasi lengkap `codero.exe` (script Python yang dijalankan perintah `codero`):
   ```cmd
   python -c "import sysconfig, os; print(os.path.join(sysconfig.get_path('scripts'), 'codero.exe'))"
   ```

   Sedangkan untuk mencari lokasi file `python.exe` yang sedang dipakai:
   ```cmd
   where python
   ```
   Atau lewat PowerShell:
   ```powershell
   (Get-Command python).Source
   ```

2. Tambahkan folder itu ke `PATH` user lewat PowerShell:
   ```powershell
   $scripts = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
   [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path","User") + ";$scripts", "User")
   ```

3. **Tutup lalu buka ulang** CMD / PowerShell / VS Code. Ini **wajib**, karena terminal lama belum membaca `PATH` baru.

4. Coba lagi:
   ```cmd
   codero list
   ```

##### Opsi B — lewat GUI (tanpa PowerShell)

1. Tekan **Win + R**, tempel perintah ini, lalu **Enter** (langsung membuka jendela Environment Variables):
   ```
   rundll32.exe sysdm.cpl,EditEnvironmentVariables
   ```
   > Alternatif: ketik `sysdm.cpl`, lalu buka tab **Advanced** → **Environment Variables...**
2. Di bagian **User variables for ...**, pilih **Path** → klik **Edit...**
3. Klik **New**, lalu tempel folder `Scripts` dari langkah 1 (contoh: `C:\Users\NAMA\AppData\Local\Python\pythoncore-3.14-64\Scripts`).
4. Klik **OK** di ketiga jendela untuk menyimpan.
5. **Tutup lalu buka ulang** CMD / PowerShell / VS Code, lalu coba `codero list`.

</details>

<details>
<summary><b>Masih belum dikenali? Buka penyebab & solusi lainnya</b></summary>

- Pastikan file `codero.exe` memang ada di folder `Scripts` tadi:
  ```powershell
  $scripts = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
  Test-Path (Join-Path $scripts "codero.exe")
  ```
  Jika hasilnya `False`, install ulang dengan Python yang sama:
  ```cmd
  python -m pip install --force-reinstall https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
  ```

- **Sudah menjalankan script PATH tapi masih `not recognized`?** Buka PowerShell **baru** (bukan terminal lama) lalu jalankan diagnostik ini:
  ```powershell
  python -m codero_cli --version
  py -m codero_cli --version
  Get-Command codero -All -ErrorAction SilentlyContinue | Format-List Name, Source
  [Environment]::GetEnvironmentVariable("Path", "User") -split ";" | Select-String -Pattern "Python.*Scripts|codero"
  ```
  - Jika `python -m codero_cli --version` berhasil (mis. `1.3.7`), package sudah benar; sementara pakai `python -m codero_cli ...` atau pastikan folder `Scripts` yang berisi `codero.exe` sudah ada di `PATH` user lalu **tutup semua jendela terminal/VS Code** dan buka lagi.
  - Jika `python` gagal tapi `py` berhasil (atau sebaliknya), berarti `codero` terpasang di Python yang berbeda. Install ulang memakai Python yang ingin dipakai (`python -m pip ...` atau `py -m pip ...`), lalu jalankan `perbaiki_path.ps1` lagi.
  - Jika script dijalankan di PowerShell **Run as Administrator** / akun lain, `PATH` yang diubah bisa milik akun berbeda. Jalankan lagi sebagai user Windows biasa yang dipakai murid.
  - Jika `codero.exe` ada di lokasi lain, cari lokasinya lalu tambahkan foldernya ke `PATH`:
    ```powershell
    Get-ChildItem "$env:LOCALAPPDATA\Python", "$env:APPDATA\Python", "$env:LOCALAPPDATA\Packages\PythonSoftwareFoundation*" -Recurse -Filter "codero.exe" -ErrorAction SilentlyContinue | Select-Object FullName
    ```

- **Punya lebih dari satu Python** (mis. 3.9, 3.12 dari Microsoft Store, 3.14)? Perintah `codero` hanya terpasang di folder `Scripts` milik Python yang dipakai saat install. Supaya tidak tertukar, selalu pakai `python -m pip ...` untuk install dan `python -m codero_cli ...` untuk menjalankan.

- **Python dari Microsoft Store** kadang menyimpan script di lokasi berbeda. Cara `python -m codero_cli ...` selalu aman dipakai.

- **Setelah `codero update` / install ulang** tapi masih tidak dikenali, berarti terminal belum di-restart. Tutup **semua** jendela terminal dan VS Code lalu buka lagi.

</details>

</details>

<details>
<summary><b>🍎 macOS — zsh: command not found: codero</b></summary>

**Otomatis (disarankan):**
```bash
curl -fsSL https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.sh | bash
```
Skrip mendeteksi shell (zsh/bash/fish) dan menambahkan folder script Python (pip + codero) ke `PATH`. Setelah itu buka ulang Terminal atau jalankan `source` file profil yang ditampilkan skrip.

**Solusi cepat (langsung jalan):** panggil lewat modul Python:

```bash
python3 -m codero_cli list
python3 -m codero_cli ambil week1 --buka
python3 -m codero_cli cek
```

**Solusi permanen (cukup sekali):**

1. Cek shell yang dipakai:
   ```bash
   echo $SHELL
   ```
   - `/bin/zsh` → file konfigurasi `~/.zshrc` (default macOS).
   - `/bin/bash` → file konfigurasi `~/.bash_profile` (atau `~/.bashrc`).
   - `/opt/homebrew/bin/fish` atau `/usr/local/bin/fish` → fish.

2. Cari lokasi folder script Python:
   ```bash
   python3 -m site --user-base
   ```
   Folder `codero` ada di `<hasil>/bin`. Contoh: `/Users/NAMA/Library/Python/3.13/bin`.

3. Tambahkan folder tersebut ke `PATH` sesuai shell:

   **zsh (default macOS):**
   ```bash
   SCRIPT_DIR="$(python3 -m site --user-base)/bin"
   echo "export PATH=\"$SCRIPT_DIR:\$PATH\"" >> ~/.zshrc
   source ~/.zshrc
   ```

   **bash:**
   ```bash
   SCRIPT_DIR="$(python3 -m site --user-base)/bin"
   echo "export PATH=\"$SCRIPT_DIR:\$PATH\"" >> ~/.bash_profile
   source ~/.bash_profile
   ```

   **fish:**
   ```fish
   fish_add_path (python3 -m site --user-base)/bin
   ```

   **Jika install memakai virtual environment `~/.codero-venv`:**
   ```bash
   echo 'export PATH="$HOME/.codero-venv/bin:$PATH"' >> ~/.zshrc   # zsh
   # atau >> ~/.bash_profile untuk bash
   source ~/.zshrc
   ```

4. Verifikasi:
   ```bash
   which codero
   codero --version
   ```
   Jika masih belum ketemu: tutup lalu buka ulang Terminal, cek `echo $PATH` sudah memuat folder tadi, dan pastikan baris `export PATH=...` ada di `~/.zshrc` (atau `~/.bash_profile`).

</details>

<details>
<summary><b>🐧 Linux — bash: codero: command not found</b></summary>

**Otomatis (disarankan):**
```bash
curl -fsSL https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.sh | bash
```
Skrip mendeteksi shell (zsh/bash/fish) dan menambahkan folder script Python (pip + codero) ke `PATH`. Setelah itu buka ulang Terminal atau jalankan `source` file profil yang ditampilkan skrip.

**Solusi cepat (langsung jalan):**

```bash
python3 -m codero_cli list
python3 -m codero_cli ambil week1 --buka
python3 -m codero_cli cek
```

**Solusi permanen (cukup sekali):**

1. Cek shell yang dipakai:
   ```bash
   echo $SHELL
   ```
   - `/bin/bash` → `~/.bashrc` (default Ubuntu/Debian/Fedora).
   - `/bin/zsh` → `~/.zshrc`.
   - fish → `fish_add_path`.

2. Cari lokasi folder script Python:
   ```bash
   python3 -m site --user-base
   ```
   Biasanya hasilnya `~/.local`, sehingga script `codero` ada di `~/.local/bin/codero`.

3. Tambahkan folder tersebut ke `PATH` sesuai shell:

   **bash (default sebagian besar distro Linux):**
   ```bash
   SCRIPT_DIR="$(python3 -m site --user-base)/bin"
   echo "export PATH=\"$SCRIPT_DIR:\$PATH\"" >> ~/.bashrc
   source ~/.bashrc
   ```

   **zsh:**
   ```bash
   SCRIPT_DIR="$(python3 -m site --user-base)/bin"
   echo "export PATH=\"$SCRIPT_DIR:\$PATH\"" >> ~/.zshrc
   source ~/.zshrc
   ```

   **fish:**
   ```fish
   fish_add_path (python3 -m site --user-base)/bin
   ```

   **Jika install memakai virtual environment `~/.codero-venv`:**
   ```bash
   echo 'export PATH="$HOME/.codero-venv/bin:$PATH"' >> ~/.bashrc   # bash
   # atau >> ~/.zshrc untuk zsh
   source ~/.bashrc
   ```

4. Verifikasi:
   ```bash
   command -v codero
   codero --version
   ```
   Jika masih belum ketemu: tutup lalu buka ulang terminal (atau logout/login), cek `echo $PATH`, dan pastikan baris `export PATH=...` sudah tersimpan di file konfigurasi shell yang benar.

</details>

<details>
<summary><b>⚠️ Catatan penting macOS / Linux</b></summary>

- **Jangan pakai `sudo pip`.** Jika muncul error `externally-managed-environment` / `externally managed`, itu proteksi `pip` dari Python sistem/Homebrew. Gunakan virtual environment seperti di bagian instalasi macOS/Linux di atas, lalu tambahkan `~/.codero-venv/bin` ke `PATH` shell kamu.
- **`python3` belum ada:**
  - macOS: `xcode-select --install`, install dari [python.org/downloads](https://www.python.org/downloads/), atau `brew install python`.
  - Ubuntu/Debian: `sudo apt update && sudo apt install python3 python3-pip python3-venv`.
  - Fedora: `sudo dnf install python3 python3-pip`.
- **Perintah `--buka` tidak membuka VS Code:**
  Pastikan perintah `code` tersedia di terminal (di VS Code: **Cmd/Ctrl + Shift + P** → cari *Shell Command: Install 'code' command in PATH*). Kalau `code` tidak ada, `codero` akan membuka folder lewat Finder (macOS) / file manager (`xdg-open` di Linux), atau menampilkan path foldernya.

</details>

<details>
<summary><b>💡 Kendala lain</b></summary>

- **Emoji tampil kotak-kotak di CMD lama (Windows):**
  Jalankan lewat **Terminal VS Code** atau **Windows Terminal** agar emoji tampil berwarna dan rapi. Di Terminal macOS/Linux emoji umumnya tampil normal.
- **Lupa folder hasil unduhan:**
  Sebelum menjalankan `codero ambil week1`, kamu bisa masuk ke Desktop/Documents dulu, misal:
  ```bash
  cd Desktop
  codero ambil week1 --buka
  ```
- **Tidak bisa terhubung ke server / `codero list` gagal:**
  Pastikan laptop terhubung internet dan tidak ada firewall/proxy yang memblokir `https://codero-python.vercel.app`.
- **Challenge Duel Monster masih `🔒 TERKUNCI`:**
  Guru belum membuka challenge tersebut. Tunggu info dari guru atau minta kode kelas kalau guru memakai mode kode.

</details>
