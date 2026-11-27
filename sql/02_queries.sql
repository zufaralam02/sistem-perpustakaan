-- ==========================================================
-- 02_queries.sql (Database: perpustakaan_db)
-- Kumpulan Query Kompleks (JOIN, Agregasi, Subquery)
-- ==========================================================

-- 1. Laporan Buku Terpopuler (JOIN + COUNT + GROUP BY)
-- Tujuan: Menampilkan buku yang paling sering dipinjam beserta sisa stoknya.
SELECT
    b.book_id,
    b.title,
    c.name AS category_name,
    COUNT(ld.book_id) AS total_dipinjam,
    b.available_copies
FROM books b
JOIN categories c ON c.category_id = b.category_id
LEFT JOIN loan_details ld ON ld.book_id = b.book_id
GROUP BY b.book_id, b.title, c.name, b.available_copies
ORDER BY total_dipinjam DESC, b.title ASC;

-- 2. Laporan Jumlah Peminjaman per Bulan (Agregasi Periode)
-- Tujuan: Memantau jumlah transaksi dan total eksemplar yang dipinjam tiap bulan.
SELECT
    TO_CHAR(l.loan_date, 'YYYY-MM') AS bulan,
    COUNT(DISTINCT l.loan_id) AS jumlah_transaksi,
    COUNT(ld.loan_detail_id) AS total_buku
FROM loans l
JOIN loan_details ld ON ld.loan_id = l.loan_id
GROUP BY TO_CHAR(l.loan_date, 'YYYY-MM')
ORDER BY bulan DESC;

-- 3. Riwayat Peminjaman per Anggota (Multi-table JOIN + LEFT JOIN fines)
-- Tujuan: Melihat histori buku yang dipinjam anggota beserta denda bila terlambat.
SELECT
    m.member_code,
    m.full_name,
    b.title,
    l.loan_date,
    l.due_date,
    ld.return_date,
    ld.status,
    COALESCE(f.amount, 0) AS denda
FROM members m
JOIN loans l ON l.member_id = m.member_id
JOIN loan_details ld ON ld.loan_id = l.loan_id
JOIN books b ON b.book_id = ld.book_id
LEFT JOIN fines f ON f.loan_detail_id = ld.loan_detail_id
ORDER BY l.loan_date DESC;

-- 4. Anggota Aktif di Atas Rata-Rata Peminjaman (Subquery + AVG + HAVING)
-- Tujuan: Mengidentifikasi anggota yang frekuensi pinjamnya melebihi rata-rata.
SELECT
    m.member_code,
    m.full_name,
    COUNT(ld.loan_detail_id) AS total_pinjam
FROM members m
JOIN loans l ON l.member_id = m.member_id
JOIN loan_details ld ON ld.loan_id = l.loan_id
GROUP BY m.member_code, m.full_name
HAVING COUNT(ld.loan_detail_id) > (
    SELECT AVG(jml)
    FROM (
        SELECT COUNT(ld2.loan_detail_id) AS jml
        FROM loans l2
        JOIN loan_details ld2 ON ld2.loan_id = l2.loan_id
        GROUP BY l2.member_id
    ) sub
)
ORDER BY total_pinjam DESC;
