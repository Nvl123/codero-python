# 📘 Panduan Guru — Mengelola Kurikulum `codero-python`

Panduan singkat ini menjelaskan cara menerbitkan repository ke GitHub untuk pertama kali, serta cara menambahkan **Week 2, Week 3, dst.** hanya dalam beberapa menit — **tanpa murid perlu install ulang `codero`**.

---

## 1. Struktur Dua Repository

Kurikulum dipisah menjadi 2 repo lokal:

| Repo lokal | Repo GitHub | Visibility | Isi |
| --- | --- | --- | --- |
| `C:\Users\ASUS\Documents\GitHub\codero-python` | `Nvl123/codero-python` | **Public** | CLI `codero_cli`, dokumentasi, script PATH |
| `C:\Users\ASUS\Documents\GitHub\codero-weeks` | `Nvl123/codero-weeks` | **Private** | Materi `weeks/` (`manifest.json` + folder week) |

Materi kurikulum **tidak boleh** ditaruh di repo public supaya tidak bisa diunduh langsung lewat GitHub.

### Push ke GitHub (sekali saja)

1. Buat repo **private** di [https://github.com/new](https://github.com/new) (login sebagai **Nvl123**):
   - **Repository name:** `codero-weeks`
   - **Visibility:** **Private**
   - Jangan centang *Add a README file*, *.gitignore*, atau *license*.
   Lalu jalankan:
   ```cmd
   cd C:\Users\ASUS\Documents\GitHub\codero-weeks
   git remote add origin https://github.com/Nvl123/codero-weeks.git
   git push -u origin main
   ```
2. Buat repo **public** `codero-python` (setelah repo lama dihapus):
   - **Visibility:** **Public** *(wajib agar murid bisa install CLI lewat CMD tanpa login GitHub)*
   - Jangan centang *Add a README file*, *.gitignore*, atau *license*.
   Lalu jalankan:
   ```cmd
   cd C:\Users\ASUS\Documents\GitHub\codero-python
   git push -u origin main
   ```
   > Jika repo public lama belum dihapus dan riwayatnya berbeda, hapus dulu repo lama di GitHub atau push dengan `git push --force -u origin main`.

Setelah itu, murid bisa install CLI:
```cmd
python -m pip install https://github.com/Nvl123/codero-python/archive/refs/heads/main.zip
```

---

## 2. Cara Menambah Week 2, Week 3, dst.

Semua perubahan materi dilakukan di repo **private** `C:\Users\ASUS\Documents\GitHub\codero-weeks`. Setiap kali ada materi minggu baru:

1. **Buat folder baru di dalam `weeks/`** di repo private tersebut, contoh:
   ```
   codero-weeks/weeks/
     manifest.json
     week01_petualangan_emoji/
     week02_game_tebak_kata/      <-- folder baru
   ```
   Isi dengan file `.py` starter/latihan untuk murid (jangan masukkan kunci jawaban di repo ini).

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
   codero list --lokal C:\Users\ASUS\Documents\GitHub\codero-weeks
   codero ambil week2 --lokal C:\Users\ASUS\Documents\GitHub\codero-weeks
   ```

4. **Commit & push ke repo private:**
   ```cmd
   cd C:\Users\ASUS\Documents\GitHub\codero-weeks
   git add .
   git commit -m "Add Week 2: Game Tebak Kata"
   git push
   ```

Selesai! Murid tidak perlu `pip install` ulang untuk mendapatkan materi baru — cukup ambil lewat CLI:
```cmd
codero list
codero ambil week2 --buka
```

---

## 3. Kapan Murid Perlu `codero update`?

- **Menambah/mengedit materi di repo private `codero-weeks`** → **TIDAK perlu** `codero update`.
- **Menambah fitur baru di kode `codero_cli/`** (repo public `codero-python`, misalnya auto-checker misi khusus untuk Week 2) → murid cukup ketik `codero update`.

---

## 4. Mengunci Week & Deploy Server Vercel

Materi tidak lagi diambil murid langsung dari GitHub. CLI memanggil **API Vercel** (`/api/list` dan `/api/ambil`), lalu server Vercel membaca repo private `codero-weeks` memakai token rahasia dan hanya mengirim materi jika akses week lolos.

### Deploy Server Vercel (sekali saja)

1. **Buat GitHub Fine-grained Token** (khusus repo `codero-weeks`):
   - Buka GitHub → *Settings* → *Developer settings* → *Personal access tokens* → *Fine-grained tokens* → *Generate new token*.
   - **Repository access:** Only select repositories → `Nvl123/codero-weeks`.
   - **Permissions:** *Contents* → **Read-only**.
   - Simpan token (contoh `github_pat_...`).
2. Buka [https://vercel.com/new](https://vercel.com/new), import repo public `Nvl123/codero-python`.
   - **Framework Preset:** Other (biarkan default).
   - **Root Directory:** `.` (root repo).
   - Deploy.
3. Buka *Project Settings* → *Environment Variables*, tambahkan:

   | Nama | Nilai | Wajib? |
   | --- | --- | --- |
   | `CODERO_GITHUB_TOKEN` | token fine-grained tadi | **Wajib** |
   | `CODERO_GITHUB_REPO` | `Nvl123/codero-weeks` | Opsional (default ini) |
   | `CODERO_GITHUB_BRANCH` | `main` | Opsional (default ini) |

   Setelah menambah env, lakukan **Redeploy**.
4. Cek di browser: `https://<domain-vercel-kamu>/api/list`. Hasil yang benar berupa JSON berisi `"curriculum"`, `"weeks"`, dan status tiap week.
5. Samakan URL server di CLI: buka `codero_cli/config.py`, ubah `DEFAULT_API_URL` ke domain Vercel kamu (mis. `https://codero-python.vercel.app`), lalu commit & push repo public. Murid tinggal `codero update`.
   - Untuk uji lokal tanpa mengubah kode, set env `CODERO_API_URL=http://127.0.0.1:8787`.

> **Catatan lisensi Vercel:** paket Hobby Vercel ditujukan untuk non-komersial. Untuk kurikulum perusahaan les, gunakan Vercel Pro (atau alternatif seperti Cloudflare Workers).

### Mengatur Kunci Akses per Week

Atur di `weeks/manifest.json` (repo private `codero-weeks`) pada entri week, di field `access`:

```json
"access": {
  "mode": "schedule",
  "open_at": "2026-12-27T09:00:00+07:00",
  "close_at": "2026-12-27T11:00:00+07:00"
}
```

| Mode | Arti |
| --- | --- |
| *(tidak ada `access`)* / `always` | Selalu terbuka |
| `schedule` | Hanya terbuka di antara `open_at` dan `close_at` |
| `key` | Hanya terbuka jika murid memasukkan `--kode` yang cocok dengan `code_hash` |
| `schedule_or_key` | Terbuka otomatis sesuai jadwal, **atau** bisa dibuka paksa kapan saja dengan `--kode` |

- Format waktu ISO 8601. Kalau tidak ditulis offset zona waktu, dianggap **WIB**. Jam yang dipakai adalah jam server Vercel (tidak bisa diakali dengan mengubah jam laptop).
- `open_at`/`close_at` boleh diisi salah satu saja (mis. hanya `close_at` untuk membuka lalu menutup otomatis).
- Untuk mode `key` / `schedule_or_key`, buat hash kode dulu:
  ```cmd
  cd C:\Users\ASUS\Documents\GitHub\codero-python
  python tools\hash_kode.py KODE_RAHASIA
  ```
  Salin hasil hash ke field `code_hash` di manifest.
- Murid mengambil dengan:
  ```cmd
  codero list
  codero ambil week1 --kode KODE_RAHASIA
  ```
- Week yang sedang terkunci menampilkan `🔒 TERKUNCI` di `codero list` (topik/summary disembunyikan). `code_hash` dan isi `access` tidak pernah dikirim ke CLI.
- Mode `--lokal` untuk guru sengaja melewati pengecekan kunci (langsung ambil dari folder repo lokal).
- Perubahan `manifest.json` di repo private langsung berlaku tanpa deploy ulang Vercel.

> Server mengunci **akses pengambilan materi**. Setelah materi terunduh ke laptop murid, file tetap bisa dikerjakan/dibagikan — ini bukan DRM untuk file yang sudah ada di laptop.

---

## 5. Tips Kelas di Windows

- Karena materi Python banyak memakai **emoji**, sarankan murid menjalankan program lewat **VS Code Terminal** atau **Windows Terminal** agar emoji tampil berwarna dan tidak error encoding.
- Jika di laptop murid muncul `'codero' is not recognized`, gunakan alternatif `python -m codero_cli ambil week1 --buka`.
- Gunakan URL `archive/refs/heads/main.zip` (sudah dipakai otomatis oleh `codero`) agar tidak terkena limit 60 request/jam GitHub API saat satu kelas memakai Wi-Fi yang sama.
- Jika folder lokal murid sudah terisi kode mereka, `codero ambil week1` **tidak akan menimpa** kecuali murid sengaja menambahkan `--ulang`.

---

## 6. Troubleshooting `'codero' is not recognized` (Untuk Guru)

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
