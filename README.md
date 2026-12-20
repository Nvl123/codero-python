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
| `codero list` | Lihat daftar misi / week yang sudah tersedia |
| `codero ambil week1` | Unduh folder misi Week 1 (`petualangan_emoji`) |
| `codero ambil week1 --buka` | Unduh lalu langsung buka di VS Code / Explorer |
| `codero cek` | Cek progres misi yang sedang kamu kerjakan |
| `codero buka` | Buka folder saat ini di VS Code / File Explorer |
| `codero update` | Perbarui `codero` ke versi terbaru |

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

- **Muncul `'codero' is not recognized`:**
  Gunakan perintah alternatif ini (hasilnya sama persis!):
  ```cmd
  python -m codero_cli list
  python -m codero_cli ambil week1 --buka
  python -m codero_cli cek
  ```
- **Emoji tampil kotak-kotak di CMD lama:**
  Jalankan lewat **Terminal VS Code** atau **Windows Terminal** agar emoji tampil berwarna dan rapi.
- **Lupa folder hasil unduhan:**
  Sebelum menjalankan `codero ambil week1`, kamu bisa masuk ke Desktop/Documents dulu, misal:
  ```cmd
  cd Desktop
  codero ambil week1 --buka
  ```
