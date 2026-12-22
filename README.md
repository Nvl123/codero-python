# 🐍 Codero Python — Ambil Misi Lewat Terminal

Selamat datang di kurikulum **Python Codero**! Dengan perintah **`codero`**, kamu bisa mengunduh misi mingguan langsung ke laptopmu (Windows, macOS, atau Linux) dan mengecek hasil kodemu otomatis — tanpa perlu install Git.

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
- Kalau belum ada Python, install dulu dari [python.org/downloads](https://www.python.org/downloads/) (Windows: centang **Add python.exe to PATH**), atau lewat Homebrew/paket sistem di macOS/Linux.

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

```bash
python3 -m pip install --user https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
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

```bash
python3 -m pip install --user https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
codero --version
```

- Jika muncul `codero: command not found` setelah install, tambahkan folder script user ke `PATH`:
  ```bash
  echo 'export PATH="$(python3 -m site --user-base)/bin:$PATH"' >> ~/.bashrc
  source ~/.bashrc
  ```
  (Kalau memakai zsh, ganti `~/.bashrc` dengan `~/.zshrc`.)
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

---

## 2. Perintah Mingguan

| Perintah | Fungsi |
| --- | --- |
| `codero list` | Lihat daftar misi / week yang tersedia beserta status `✅ DIBUKA` / `🔒 TERKUNCI` |
| `codero ambil week1` | Unduh folder misi Week 1 (`petualangan_emoji`) |
| `codero ambil week1 --buka` | Unduh lalu langsung buka di VS Code / File Explorer (Windows) / Finder (macOS) / file manager (Linux) |
| `codero ambil week1 --kode KODE` | Buka paksa week yang dikunci dengan kode dari guru |
| `codero cek` | Cek progres misi yang sedang kamu kerjakan |
| `codero buka` | Buka folder saat ini di VS Code / file manager |
| `codero update` | Perbarui `codero` ke versi terbaru |

> Jika week masih `🔒 TERKUNCI`, artinya week itu belum dibuka oleh guru (week baru otomatis terkunci) atau jadwalnya belum tiba. Tunggu info dari guru atau minta kode kelas. Topik week yang terkunci disembunyikan sampai dibuka.

### Contoh Mulai Week 1

```bash
codero ambil week1 --buka
cd petualangan_emoji
codero cek
```

Kerjakan file berurutan dari `01_misi_salam_emoji.py` sampai `05_tantangan_bonus.py`, lalu jalankan `codero cek` untuk melihat lencana yang kamu dapatkan! 🏅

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

### Windows: `'codero' is not recognized`

Ini **bukan error kode** dan **tidak perlu environment variable khusus**. Penyebab paling umum: folder `Scripts` Python belum masuk ke `PATH` Windows, atau di laptop ada lebih dari satu versi Python.

**Solusi cepat (langsung jalan, tanpa setting apa pun):**
Ganti `codero` dengan `python -m codero_cli`. Hasilnya **sama persis**:
```cmd
python -m codero_cli list
python -m codero_cli ambil week1 --buka
python -m codero_cli cek
```

**Solusi permanen (cukup sekali) — pilih salah satu cara di bawah:**

<details>
<summary><b>Cara 1 (Disarankan): Otomatis — satu perintah, tanpa copy-paste</b></summary>

Jalankan **satu perintah** ini di **CMD**:

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex (irm 'https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.ps1')"
```

Atau di **PowerShell**:

```powershell
irm https://raw.githubusercontent.com/Nvl123/codero-python/main/perbaiki_path.ps1 | iex
```

Script itu akan mencari folder `Scripts` Python secara otomatis, menambahkannya ke `PATH` (tanpa duplikat), lalu mengecek apakah `codero` sudah bisa dipakai. Setelah itu, **tutup lalu buka ulang** CMD / PowerShell / VS Code, lalu coba:
```cmd
codero list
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

- **Punya lebih dari satu Python** (mis. 3.9, 3.12 dari Microsoft Store, 3.14)? Perintah `codero` hanya terpasang di folder `Scripts` milik Python yang dipakai saat install. Supaya tidak tertukar, selalu pakai `python -m pip ...` untuk install dan `python -m codero_cli ...` untuk menjalankan.

- **Python dari Microsoft Store** kadang menyimpan script di lokasi berbeda. Cara `python -m codero_cli ...` selalu aman dipakai.

- **Setelah `codero update` / install ulang** tapi masih tidak dikenali, berarti terminal belum di-restart. Tutup semua jendela terminal lalu buka lagi.

</details>

### macOS / Linux: `codero: command not found`

1. **Solusi cepat:** jalankan lewat modul Python:
   ```bash
   python3 -m codero_cli list
   python3 -m codero_cli ambil week1 --buka
   python3 -m codero_cli cek
   ```
2. **Solusi permanen:** tambahkan folder script ke `PATH`.
   - Jika install memakai `pip install --user`, folder script ada di `$(python3 -m site --user-base)/bin`:
     ```bash
     echo 'export PATH="$(python3 -m site --user-base)/bin:$PATH"' >> ~/.bashrc
     source ~/.bashrc
     ```
     Untuk macOS dengan zsh atau Linux dengan zsh, ganti `~/.bashrc` menjadi `~/.zshrc`.
   - Jika install memakai virtual environment `~/.codero-venv`:
     ```bash
     echo 'export PATH="$HOME/.codero-venv/bin:$PATH"' >> ~/.bashrc
     source ~/.bashrc
     ```
3. Setelah itu tutup dan buka ulang terminal, lalu cek:
   ```bash
   codero --version
   ```

**Catatan macOS / Linux lainnya:**

- **Error `externally-managed-environment` / `externally managed`:**
  Ini proteksi `pip` dari Python sistem/Homebrew. Jangan pakai `sudo pip`. Gunakan virtual environment seperti di bagian instalasi macOS/Linux di atas.
- **`python3` belum ada:**
  - macOS: `xcode-select --install` atau install dari [python.org/downloads](https://www.python.org/downloads/) / `brew install python`.
  - Ubuntu/Debian: `sudo apt update && sudo apt install python3 python3-pip python3-venv`.
  - Fedora: `sudo dnf install python3 python3-pip`.
- **Perintah `--buka` tidak membuka VS Code:**
  Pastikan perintah `code` tersedia di terminal (di VS Code: **Ctrl/Cmd + Shift + P** → cari *Shell Command: Install 'code' command in PATH*). Kalau `code` tidak ada, `codero` akan membuka folder lewat Finder (macOS) / file manager (Linux), atau menampilkan path foldernya.

### Kendala lain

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
