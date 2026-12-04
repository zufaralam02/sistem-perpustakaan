-- ==========================================================
-- 01_schema_seed.sql (Database: perpustakaan_db)
-- DDL 6 Tabel (3NF), 1 Trigger, dan Data Awal
-- ==========================================================

DROP TABLE IF EXISTS fines CASCADE;
DROP TABLE IF EXISTS loan_details CASCADE;
DROP TABLE IF EXISTS loans CASCADE;
DROP TABLE IF EXISTS books CASCADE;
DROP TABLE IF EXISTS members CASCADE;
DROP TABLE IF EXISTS categories CASCADE;

-- 1. Tabel Kategori Buku
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    fine_rate   INTEGER NOT NULL DEFAULT 1000 CHECK (fine_rate >= 0)
);

-- 2. Tabel Buku
CREATE TABLE books (
    book_id          SERIAL PRIMARY KEY,
    isbn             VARCHAR(20) NOT NULL UNIQUE,
    title            VARCHAR(200) NOT NULL,
    author           VARCHAR(150) NOT NULL,
    category_id      INTEGER NOT NULL REFERENCES categories(category_id) ON DELETE RESTRICT,
    total_copies     INTEGER NOT NULL CHECK (total_copies >= 0),
    available_copies INTEGER NOT NULL CHECK (available_copies >= 0 AND available_copies <= total_copies)
);

-- 3. Tabel Anggota
CREATE TABLE members (
    member_id   SERIAL PRIMARY KEY,
    member_code VARCHAR(20) NOT NULL UNIQUE,
    full_name   VARCHAR(150) NOT NULL,
    email       VARCHAR(150) NOT NULL UNIQUE,
    phone       VARCHAR(25) NOT NULL,
    status      VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive'))
);

-- 4. Tabel Peminjaman (Header)
CREATE TABLE loans (
    loan_id   SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES members(member_id) ON DELETE RESTRICT,
    loan_date DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date  DATE NOT NULL CHECK (due_date >= loan_date),
    status    VARCHAR(20) NOT NULL DEFAULT 'borrowed' CHECK (status IN ('borrowed', 'returned'))
);

-- 5. Tabel Detail Peminjaman
CREATE TABLE loan_details (
    loan_detail_id SERIAL PRIMARY KEY,
    loan_id        INTEGER NOT NULL REFERENCES loans(loan_id) ON DELETE CASCADE,
    book_id        INTEGER NOT NULL REFERENCES books(book_id) ON DELETE RESTRICT,
    return_date    DATE,
    status         VARCHAR(20) NOT NULL DEFAULT 'borrowed' CHECK (status IN ('borrowed', 'returned')),
    UNIQUE (loan_id, book_id)
);

-- 6. Tabel Denda
CREATE TABLE fines (
    fine_id        SERIAL PRIMARY KEY,
    loan_detail_id INTEGER NOT NULL UNIQUE REFERENCES loan_details(loan_detail_id) ON DELETE CASCADE,
    days_late      INTEGER NOT NULL CHECK (days_late > 0),
    amount         INTEGER NOT NULL CHECK (amount > 0),
    paid_status    VARCHAR(20) NOT NULL DEFAULT 'unpaid' CHECK (paid_status IN ('unpaid', 'paid'))
);

-- ==========================================================
-- TRIGGER: Otomatis ubah loans.status menjadi 'returned'
-- jika seluruh buku dalam transaksi tersebut sudah kembali
-- ==========================================================
CREATE OR REPLACE FUNCTION update_status_pinjam()
RETURNS TRIGGER AS $$
DECLARE
    sisa_dipinjam INTEGER;
BEGIN
    SELECT COUNT(*) INTO sisa_dipinjam
    FROM loan_details
    WHERE loan_id = NEW.loan_id AND status = 'borrowed';

    IF sisa_dipinjam = 0 THEN
        UPDATE loans SET status = 'returned' WHERE loan_id = NEW.loan_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_status_pinjam
AFTER UPDATE OF status ON loan_details
FOR EACH ROW
EXECUTE FUNCTION update_status_pinjam();

-- ==========================================================
-- DATA AWAL (SEED)
-- ==========================================================
INSERT INTO categories (name, fine_rate) VALUES
('Teknologi', 1000),
('Fiksi', 1000),
('Bisnis', 1000),
('Referensi', 2000);

INSERT INTO books (isbn, title, author, category_id, total_copies, available_copies) VALUES
('978-0132350884', 'Clean Code', 'Robert C. Martin', 1, 4, 3),
('978-0078022159', 'Database System Concepts', 'Silberschatz', 4, 3, 2),
('978-1718502703', 'Python Crash Course', 'Eric Matthes', 1, 5, 5),
('978-9793062792', 'Laskar Pelangi', 'Andrea Hirata', 2, 4, 4),
('978-0735211292', 'Atomic Habits', 'James Clear', 3, 3, 3),
('978-0262046305', 'Introduction to Algorithms', 'Thomas Cormen', 4, 2, 2);

INSERT INTO members (member_code, full_name, email, phone, status) VALUES
('MEM-001', 'Yohannes Bandung Bondowoso', 'yohannes@uph.edu', '08121000001', 'active'),
('MEM-002', 'Davin Savero', 'davin@uph.edu', '08121000002', 'active'),
('MEM-003', 'Rofiif Zufar Allam', 'rofiif@uph.edu', '08121000003', 'active'),
('MEM-004', 'Muhammad Firmansyah Effendi', 'firmansyah@uph.edu', '08121000004', 'active'),
('MEM-005', 'Nadia Kusuma', 'nadia@uph.edu', '08121000005', 'inactive');

-- Data transaksi contoh (3 transaksi selesai + 2 transaksi aktif)
INSERT INTO loans (member_id, loan_date, due_date, status) VALUES
(1, '2026-09-10', '2026-09-17', 'returned'),
(2, '2026-10-05', '2026-10-12', 'returned'),
(3, '2026-11-01', '2026-11-08', 'returned'),
(1, CURRENT_DATE - 2, CURRENT_DATE + 5, 'borrowed'),
(3, CURRENT_DATE - 10, CURRENT_DATE - 3, 'borrowed');

INSERT INTO loan_details (loan_id, book_id, return_date, status) VALUES
(1, 1, '2026-09-15', 'returned'),
(1, 3, '2026-09-16', 'returned'),
(2, 2, '2026-10-15', 'returned'),
(3, 1, '2026-11-07', 'returned'),
(3, 5, '2026-11-08', 'returned'),
(4, 1, NULL, 'borrowed'),
(5, 2, NULL, 'borrowed');

-- Contoh denda dari Loan 2 (terlambat 3 hari x Rp2.000 = Rp6.000)
INSERT INTO fines (loan_detail_id, days_late, amount, paid_status)
VALUES (3, 3, 6000, 'paid');
