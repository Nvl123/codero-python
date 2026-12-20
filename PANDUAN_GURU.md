# 📘 Panduan Guru — Mengelola Kurikulum `codero-python`

Panduan singkat ini menjelaskan cara menerbitkan repository ke GitHub untuk pertama kali, serta cara menambahkan **Week 2, Week 3, dst.** hanya dalam beberapa menit — **tanpa murid perlu install ulang `codero`**.

---

## 1. Publish Pertama Kali ke GitHub (Sekali Saja)

Repository lokal sudah siap di:
`C:\Users\ASUS\Documents\GitHub\codero-python`

1. Buka [https://github.com/new](https://github.com/new) (pastikan login sebagai **Nvl123**).
2. Isi:
   - **Repository name:** `codero-python`
   - **Visibility:** **Public** *(wajib agar murid bisa mengunduh lewat CMD tanpa login GitHub)*
   - **Jangan centang** *Add a README file*, *.gitignore*, atau *license* (karena sudah dibuat lokal).
3. Klik **Create repository**.
4. Jalankan 2 perintah ini di PowerShell / CMD:
   ```cmd
   cd C:\Users\ASUS\Documents\GitHub\codero-python
   git remote add origin https://github.com/Nvl123/codero-python.git
   git push -u origin main
   ```

Setelah itu, murid langsung bisa memakai:
```cmd
python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
codero ambil week1 --buka
```

---

## 2. Cara Menambah Week 2, Week 3, dst.

Setiap kali ada materi minggu baru:

1. **Buat folder baru di dalam `weeks/`**, contoh:
   ```
   weeks/
     manifest.json
     week01_petualangan_emoji/
     week02_game_tebak_kata/      <-- folder baru
   ```
   Isi dengan file `.py` starter/latihan untuk murid (jangan masukkan kunci jawaban di repo publik!).

2. **Tambahkan 1 entri di `weeks/manifest.json`:**
   ```json
   {
     "id": "week2",
     "number": 2,
     "folder": "week02_game_tebak_kata",
     "target_dir": "game_tebak_kata",
     "title": "Game Tebak Kata — Loop & List",
     "summary": "while loop, list, random.choice()",
     "aliases": ["2", "02", "w2", "week02", "tebak_kata"],
     "checker": "generic_syntax"
   }
   ```
   > Selama `checker` diisi `"generic_syntax"`, `codero cek` otomatis mengecek apakah semua file `.py` murid bebas error sintaks! Jika nanti ingin auto-checker khusus per misi, tambahkan fungsi checker di `codero_cli/checker.py`.

3. **Uji dulu di lokal (sebelum push):**
   ```cmd
   codero list --lokal C:\Users\ASUS\Documents\GitHub\codero-python
   codero ambil week2 --lokal C:\Users\ASUS\Documents\GitHub\codero-python
   ```

4. **Commit & push ke GitHub:**
   ```cmd
   cd C:\Users\ASUS\Documents\GitHub\codero-python
   git add .
   git commit -m "Add Week 2: Game Tebak Kata"
   git push
   ```

Selesai! Dalam hitungan detik, semua murid langsung bisa mengetik:
```cmd
codero list
codero ambil week2 --buka
```
**Murid tidak perlu menjalankan `pip install` ulang** karena `codero` selalu membaca `weeks/manifest.json` terbaru dari GitHub.

---

## 3. Kapan Murid Perlu `codero update`?

- **Menambah/mengedit materi di `weeks/`** → **TIDAK perlu** `codero update`.
- **Menambah fitur baru di kode `codero_cli/`** (misalnya auto-checker misi khusus untuk Week 2) → murid cukup ketik `codero update`.

---

## 4. Tips Kelas di Windows

- Karena materi Python banyak memakai **emoji**, sarankan murid menjalankan program lewat **VS Code Terminal** atau **Windows Terminal** agar emoji tampil berwarna dan tidak error encoding.
- Jika di laptop murid muncul `'codero' is not recognized`, gunakan alternatif `python -m codero_cli ambil week1 --buka`.
- Gunakan URL `archive/refs/heads/main.zip` (sudah dipakai otomatis oleh `codero`) agar tidak terkena limit 60 request/jam GitHub API saat satu kelas memakai Wi-Fi yang sama.
- Jika folder lokal murid sudah terisi kode mereka, `codero ambil week1` **tidak akan menimpa** kecuali murid sengaja menambahkan `--ulang`.

---

## 5. Troubleshooting `'codero' is not recognized` (Untuk Guru)

Pesan ini **bukan bug** dan **tidak butuh environment variable khusus**. Artinya folder `Scripts` Python tidak ada di `PATH`, atau laptop murid punya beberapa versi Python. Ini langkah menanganinya:

**Langkah 1 — Cek apakah `codero.exe` benar-benar terpasang:**
```powershell
$scripts = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
$scripts
Test-Path (Join-Path $scripts "codero.exe")
```
- Jika `True`: file sudah ada, tinggal tambahkan `$scripts` ke `PATH` (Langkah 2).
- Jika `False`: install ulang dengan Python yang aktif:
  ```cmd
  python -m pip install --force-reinstall https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
  ```

**Langkah 2 — Tambahkan folder Scripts ke `PATH` user:**
```powershell
$scripts = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
[Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path","User") + ";$scripts", "User")
```
Lalu **tutup dan buka ulang** terminal/VS Code. Setelah itu `codero list` bisa dipakai.

**Langkah 2b — Cara manual lewat GUI (alternatif Langkah 2, tanpa PowerShell):**
1. Tekan **Win + R**, tempel perintah ini, lalu **Enter** (langsung membuka Environment Variables):
   ```
   rundll32.exe sysdm.cpl,EditEnvironmentVariables
   ```
   > Alternatif: ketik `sysdm.cpl`, lalu buka tab **Advanced** → **Environment Variables...**
2. Di **User variables for ...**, pilih **Path** → **Edit...**
3. Klik **New**, tempel folder `Scripts` hasil Langkah 1 (contoh: `C:\Users\NAMA\AppData\Local\Python\pythoncore-3.14-64\Scripts`).
4. **OK** di ketiga jendela untuk menyimpan.
5. **Tutup dan buka ulang** terminal/VS Code, lalu coba `codero list`.

**Langkah 3 — Solusi cepat tanpa setting apa pun:**
Selalu bisa memakai bentuk modul (hasil sama persis):
```cmd
python -m codero_cli list
python -m codero_cli ambil week1 --buka
python -m codero_cli cek
```

**Catatan penting soal multi-Python:**
- Laptop dengan beberapa Python (mis. 3.9 + 3.12 Store + 3.14) sering tertukar. `codero.exe` hanya ada di folder `Scripts` milik Python yang dipakai saat `pip install`.
- Paling aman: install dan jalankan **selalu** lewat `python -m pip ...` dan `python -m codero_cli ...` agar memakai Python yang sama.
- Python dari **Microsoft Store** kadang menaruh script di lokasi berbeda; bentuk `python -m codero_cli` selalu aman.
