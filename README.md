# 🐍 Codero Python — Ambil Misi Lewat CMD

Selamat datang di kurikulum **Python Codero**! Dengan perintah **`codero`**, kamu bisa mengunduh misi mingguan langsung ke laptopmu dan mengecek hasil kodemu otomatis — tanpa perlu install Git.

---

## 1. Install `codero` (Cukup Sekali Saja!)

Buka **Command Prompt (CMD)** atau **Terminal VS Code**, lalu jalankan perintah ini:

```cmd
python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
```

> **Catatan:** Perintah di atas hanya perlu dilakukan **sekali di pertemuan pertama**. Untuk minggu-minggu berikutnya, kamu tidak perlu install ulang!

---

## 2. Perintah Mingguan

| Perintah | Fungsi |
| --- | --- |
| `codero list` | Lihat daftar misi / week yang tersedia beserta status `✅ DIBUKA` / `🔒 TERKUNCI` |
| `codero ambil week1` | Unduh folder misi Week 1 (`petualangan_emoji`) |
| `codero ambil week1 --buka` | Unduh lalu langsung buka di VS Code / Explorer |
| `codero ambil week1 --kode KODE` | Buka paksa week yang dikunci dengan kode dari guru |
| `codero cek` | Cek progres misi yang sedang kamu kerjakan |
| `codero buka` | Buka folder saat ini di VS Code / File Explorer |
| `codero update` | Perbarui `codero` ke versi terbaru |

> Jika week masih `🔒 TERKUNCI`, tunggu jadwal buka dari guru atau minta kode kelas. Topik week yang terkunci disembunyikan sampai waktunya dibuka.

### Contoh Mulai Week 1

```cmd
codero ambil week1 --buka
cd petualangan_emoji
codero cek
```

Kerjakan file berurutan dari `01_misi_salam_emoji.py` sampai `05_tantangan_bonus.py`, lalu jalankan `codero cek` untuk melihat lencana yang kamu dapatkan! 🏅

---

## 3. Opsi Tambahan Saat Mengambil Misi

- Simpan dengan nama folder berbeda:
  ```cmd
  codero ambil week1 --ke week1_namaku
  ```
- Unduh ulang dari awal (hati-hati, isi folder lama akan ditimpa):
  ```cmd
  codero ambil week1 --ulang
  ```

---

## 4. Jika Ada Kendala (Troubleshooting)

### `'codero' is not recognized` — perintah `codero` tidak dikenali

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

### Kendala lain

- **Emoji tampil kotak-kotak di CMD lama:**
  Jalankan lewat **Terminal VS Code** atau **Windows Terminal** agar emoji tampil berwarna dan rapi.
- **Lupa folder hasil unduhan:**
  Sebelum menjalankan `codero ambil week1`, kamu bisa masuk ke Desktop/Documents dulu, misal:
  ```cmd
  cd Desktop
  codero ambil week1 --buka
  ```
