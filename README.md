# sistem-perpustakaan - Sistem Informasi Peminjaman & Pengembalian Buku Perpustakaan

Aplikasi desktop manajemen perpustakaan untuk Proyek UAS Terintegrasi **Sistem Basis Data (SBD)** dan **Pemrograman Berorientasi Objek (PBO - AKK 1904)** - Universitas Pelita Harapan.

## Anggota Kelompok
1. Yohannes Bandung Bondowoso (`01085250015`)
2. Davin Savero (`01085250016`)
3. Rofiif Zufar Allam (`01085240018`)
4. Muhammad Firmansyah Effendi (`01085250020`)

## Struktur Proyek
```text
sistem-perpustakaan/
├── db.py           # Koneksi PostgreSQL (Singleton Pattern)
├── models.py       # 6 entitas OOP (4 Pilar OOP) & Strategy Pattern denda
├── manager.py      # CRUD database (%s), transaksi ACID (COMMIT/ROLLBACK), & 3 laporan
├── main.py         # Aplikasi Desktop GUI Tkinter (4 tab operasional, tanpa SQL langsung)
├── test_app.py     # 12 unit test menggunakan unittest bawaan Python
├── sql/
│   ├── 01_schema_seed.sql   # DDL 6 tabel 3NF, 1 trigger (trg_status_pinjam), dan data awal
│   └── 02_queries.sql       # 4 query kompleks (JOIN, agregasi, subquery HAVING)
└── docs/
    ├── Laporan_UAS_Terintegrasi_SBD_PBO_Sistem_Perpustakaan.docx
    ├── presentasi/
    │   ├── index.html       # Slide interaktif Reveal.js 11 slide (tema Cartographic Atlas Folio)
    │   └── styles.css
    ├── erd.png
    └── uml.png
```

## Skema Database (`perpustakaan_db`, 6 Tabel 3NF)

| No | Tabel | Jenis | Fungsi Utama |
|----|-------|-------|--------------|
| 1 | `categories` | Master | Daftar kategori buku dan tarif denda harian (`fine_rate`). |
| 2 | `books` | Master | Katalog buku dan stok eksemplar (`total_copies`, `available_copies`). |
| 3 | `members` | Master | Data identitas anggota dan status keaktifan (`active` / `inactive`). |
| 4 | `loans` | Transaksi | Header peminjaman (anggota, tanggal pinjam, jatuh tempo +7 hari, status). |
| 5 | `loan_details` | Transaksi | Detail tiap buku per transaksi, tanggal kembali, dan status per item. |
| 6 | `fines` | Transaksi | Catatan denda keterlambatan (`days_late`, `amount`, `paid_status`). |

- **Trigger Otomatis (`trg_status_pinjam`):** Terpasang pada `loan_details`. Saat seluruh buku dalam satu transaksi sudah dikembalikan (`status = 'returned'`), status header `loans.status` otomatis diperbarui menjadi `'returned'`.

## Cara Menjalankan

### 1. Clone & Siapkan Environment (Khusus Instalasi Pertama)
```bash
git clone https://github.com/zufaralam02/sistem-perpustakaan.git
cd sistem-perpustakaan
```

Buat virtual environment dan install library:
- **macOS / Linux:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```
- **Windows (PowerShell / CMD):**
  ```powershell
  python -m venv .venv
  .venv\Scripts\activate
  pip install -r requirements.txt
  ```

Salin file konfigurasi database lalu sesuaikan `DB_PASSWORD` PostgreSQL lokal:
- **macOS / Linux:** `cp .env.example .env`
- **Windows:** `copy .env.example .env`

### 2. Import / Reset Database PostgreSQL (`perpustakaan_db`)
Pastikan layanan PostgreSQL sudah aktif, buat database kosong bernama `perpustakaan_db` (lewat pgAdmin atau `createdb -U postgres perpustakaan_db`), lalu jalankan skrip skema + data awal:

- **Via Terminal (`psql`):**
  ```bash
  psql -U postgres -d perpustakaan_db -f sql/01_schema_seed.sql
  ```
- **Via pgAdmin:** Klik kanan `perpustakaan_db` -> *Query Tool* -> buka `sql/01_schema_seed.sql` -> tekan **Execute (F5)**.

*(Skrip `sql/01_schema_seed.sql` aman dijalankan ulang kapan saja untuk mereset 6 tabel, trigger, dan data awal termasuk simulasi Loan #5 yang terlambat 3 hari).*

### 3. Jalankan Aplikasi Desktop (GUI Tkinter 4 Tab)
- **macOS / Linux:**
  ```bash
  .venv/bin/python main.py
  ```
- **Windows:**
  ```powershell
  .venv\Scripts\python main.py
  ```

### 4. Jalankan 12 Unit Test (`unittest`)
- **macOS / Linux:**
  ```bash
  .venv/bin/python -m unittest test_app.py -v
  ```
- **Windows:**
  ```powershell
  .venv\Scripts\python -m unittest test_app.py -v
  ```
Hasil yang diharapkan: `Ran 12 tests in 0.001s` -> **`OK`**.

### 5. Buka Slide Presentasi Interaktif (Reveal.js)
Buka file `docs/presentasi/index.html` di browser (Chrome / Safari / Edge):
- **macOS:** `open docs/presentasi/index.html`
- **Windows:** `start docs\presentasi\index.html`

Kontrol navigasi slide:
- Panah kiri/kanan atau tombol **Prev / Next** untuk pindah slide, atau klik 3 babak di bar atas.
- Tekan **`S`** untuk membuka *Speaker Notes* (catatan presenter & estimasi durasi).
- Tekan **`O`** untuk membuka *Peta Slide* (ringkasan seluruh 11 slide).
- Tambahkan `?print-pdf` di ujung URL browser lalu tekan **Print -> Save as PDF** untuk mengekspor slide ke format PDF lanskap.
