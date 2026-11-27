# sistem-perpustakaan - Sistem Informasi Peminjaman & Pengembalian Buku Perpustakaan

Aplikasi desktop manajemen perpustakaan untuk Proyek UAS Terintegrasi **Sistem Basis Data (SBD)** dan **Pemrograman Berorientasi Objek (PBO)** - Universitas Pelita Harapan.

## Anggota Kelompok
1. Yohannes Bandung Bondowoso (`01085250015`)
2. Davin Safero (`01085250016`)
3. Rofiif Zufar Allam (`01085240018`)
4. Muhammad Firmansya Effendi (`01085250020`)

## Struktur Proyek
```text
sistem-perpustakaan/
├── db.py           # Koneksi PostgreSQL (Singleton Pattern)
├── models.py       # 6 entitas OOP (4 Pilar OOP) & Strategy Pattern denda
├── manager.py      # CRUD database, transaksi ACID (COMMIT/ROLLBACK), & laporan
├── main.py         # Aplikasi Desktop GUI Tkinter (4 tab operasional)
├── test_app.py     # 12 unit test menggunakan unittest bawaan Python
├── sql/
│   ├── 01_schema_seed.sql   # DDL 6 tabel 3NF, 1 trigger, dan data awal
│   └── 02_queries.sql       # 4 query kompleks (JOIN, agregasi, subquery)
└── docs/
    ├── Laporan_UAS_SBD_Sistem_Perpustakaan.docx
    ├── Laporan_UAS_PBO_Sistem_Perpustakaan.docx
    ├── Presentasi_UAS_Sistem_Perpustakaan.pptx
    ├── erd.png
    └── uml.png
```

## Cara Menjalankan
1. Buat virtual environment & install library:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Salin `.env.example` menjadi `.env` dan sesuaikan koneksi PostgreSQL.
3. Buat database `perpustakaan_db`, lalu jalankan `sql/01_schema_seed.sql`.
4. Jalankan aplikasi:
   ```bash
   python3 main.py
   ```
5. Jalankan unit test:
   ```bash
   python3 -m unittest test_app.py -v
   ```
