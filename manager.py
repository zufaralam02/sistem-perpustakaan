"""Pengelola CRUD database, transaksi ACID (COMMIT/ROLLBACK), dan laporan agregasi."""

from datetime import date, timedelta
import psycopg2
from db import Database
from models import pilih_strategi_denda


class PerpustakaanManager:
    """Satu kelas terpusat untuk akses SQL berparameter dan transaksi ACID."""

    MAX_BUKU_AKTIF = 3
    LAMA_PINJAM_HARI = 7

    def __init__(self, db=None):
        self.db = db or Database.get_instance()

    def _query(self, sql, params=()):
        conn = self.db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
        finally:
            conn.close()

    def _exec(self, sql, params=(), err_msg="Operasi database gagal karena melanggar aturan relasi/duplikasi."):
        conn = self.db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                affected = cur.rowcount
            conn.commit()
            return affected
        except psycopg2.IntegrityError:
            conn.rollback()
            raise ValueError(err_msg)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ---------- CRUD KATEGORI ----------
    def get_categories(self):
        return self._query("SELECT category_id, name, fine_rate FROM categories ORDER BY category_id;")

    def add_category(self, category):
        self._exec(
            "INSERT INTO categories (name, fine_rate) VALUES (%s, %s);",
            (category.name, category.fine_rate),
            "Nama kategori sudah terdaftar.",
        )

    def update_category(self, category):
        self._exec(
            "UPDATE categories SET name = %s, fine_rate = %s WHERE category_id = %s;",
            (category.name, category.fine_rate, category.id),
            "Nama kategori sudah digunakan kategori lain.",
        )

    def delete_category(self, category_id):
        self._exec(
            "DELETE FROM categories WHERE category_id = %s;",
            (category_id,),
            "Kategori tidak bisa dihapus karena masih dipakai oleh buku.",
        )

    # ---------- CRUD BUKU ----------
    def get_books(self, keyword=""):
        if keyword.strip():
            pola = f"%{keyword.strip()}%"
            return self._query(
                """
                SELECT b.book_id, b.isbn, b.title, b.author, c.name,
                       b.available_copies, b.total_copies, b.category_id
                FROM books b
                JOIN categories c ON c.category_id = b.category_id
                WHERE b.title ILIKE %s OR b.author ILIKE %s OR b.isbn ILIKE %s
                ORDER BY b.book_id;
                """,
                (pola, pola, pola),
            )
        return self._query(
            """
            SELECT b.book_id, b.isbn, b.title, b.author, c.name,
                   b.available_copies, b.total_copies, b.category_id
            FROM books b
            JOIN categories c ON c.category_id = b.category_id
            ORDER BY b.book_id;
            """
        )

    def add_book(self, book):
        self._exec(
            """
            INSERT INTO books (isbn, title, author, category_id, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s);
            """,
            (book.isbn, book.title, book.author, book.category_id, book.total_copies, book.available_copies),
            "ISBN buku sudah terdaftar.",
        )

    def update_book(self, book):
        self._exec(
            """
            UPDATE books
            SET isbn = %s, title = %s, author = %s, category_id = %s,
                total_copies = %s, available_copies = %s
            WHERE book_id = %s;
            """,
            (book.isbn, book.title, book.author, book.category_id, book.total_copies, book.available_copies, book.id),
            "ISBN sudah digunakan buku lain.",
        )

    def delete_book(self, book_id):
        self._exec(
            "DELETE FROM books WHERE book_id = %s;",
            (book_id,),
            "Buku tidak bisa dihapus karena tercatat pada riwayat peminjaman.",
        )

    # ---------- CRUD ANGGOTA & RIWAYAT ----------
    def get_members(self):
        return self._query(
            "SELECT member_id, member_code, full_name, email, phone, status FROM members ORDER BY member_id;"
        )

    def add_member(self, member):
        self._exec(
            "INSERT INTO members (member_code, full_name, email, phone, status) VALUES (%s, %s, %s, %s, %s);",
            (member.member_code, member.full_name, member.email, member.phone, member.status),
            "Kode anggota atau email sudah terdaftar.",
        )

    def update_member(self, member):
        self._exec(
            """
            UPDATE members
            SET member_code = %s, full_name = %s, email = %s, phone = %s, status = %s
            WHERE member_id = %s;
            """,
            (member.member_code, member.full_name, member.email, member.phone, member.status, member.id),
            "Kode anggota atau email sudah dipakai anggota lain.",
        )

    def delete_member(self, member_id):
        self._exec(
            "DELETE FROM members WHERE member_id = %s;",
            (member_id,),
            "Anggota tidak bisa dihapus karena memiliki riwayat peminjaman.",
        )

    def get_member_history(self, member_id):
        return self._query(
            """
            SELECT l.loan_id, b.title, l.loan_date, l.due_date, ld.return_date,
                   ld.status, COALESCE(f.amount, 0), COALESCE(f.paid_status, '-')
            FROM loans l
            JOIN loan_details ld ON ld.loan_id = l.loan_id
            JOIN books b ON b.book_id = ld.book_id
            LEFT JOIN fines f ON f.loan_detail_id = ld.loan_detail_id
            WHERE l.member_id = %s
            ORDER BY l.loan_date DESC;
            """,
            (member_id,),
        )

    # ---------- TRANSAKSI ACID: PEMINJAMAN & PENGEMBALIAN ----------
    def pinjam_buku(self, member_id, book_ids, loan_date=None):
        """Transaksi ACID peminjaman: simpan loans + loan_details + kurangi stok."""
        if not book_ids:
            raise ValueError("Pilih minimal 1 buku untuk dipinjam.")
        if len(set(book_ids)) != len(book_ids):
            raise ValueError("Tidak boleh meminjam judul buku yang sama ganda dalam 1 transaksi.")

        tgl_pinjam = loan_date or date.today()
        jatuh_tempo = tgl_pinjam + timedelta(days=self.LAMA_PINJAM_HARI)

        conn = self.db.connect()
        try:
            with conn.cursor() as cur:
                # 1. Kunci & cek status anggota
                cur.execute("SELECT status FROM members WHERE member_id = %s FOR UPDATE;", (member_id,))
                row_m = cur.fetchone()
                if not row_m:
                    raise ValueError("Anggota tidak ditemukan.")
                if row_m[0] != "active":
                    raise ValueError("Anggota berstatus tidak aktif.")

                # 2. Cek denda belum lunas
                cur.execute(
                    """
                    SELECT COUNT(*) FROM fines f
                    JOIN loan_details ld ON ld.loan_detail_id = f.loan_detail_id
                    JOIN loans l ON l.loan_id = ld.loan_id
                    WHERE l.member_id = %s AND f.paid_status = 'unpaid';
                    """,
                    (member_id,),
                )
                if cur.fetchone()[0] > 0:
                    raise ValueError("Anggota masih memiliki denda belum lunas.")

                # 3. Cek batas maksimal 3 buku aktif
                cur.execute(
                    """
                    SELECT COUNT(*) FROM loan_details ld
                    JOIN loans l ON l.loan_id = ld.loan_id
                    WHERE l.member_id = %s AND ld.status = 'borrowed';
                    """,
                    (member_id,),
                )
                aktif = cur.fetchone()[0]
                if aktif + len(book_ids) > self.MAX_BUKU_AKTIF:
                    raise ValueError(f"Maksimal {self.MAX_BUKU_AKTIF} buku aktif (aktif saat ini: {aktif}).")

                # 4. Insert header loans
                cur.execute(
                    "INSERT INTO loans (member_id, loan_date, due_date, status) VALUES (%s, %s, %s, 'borrowed') RETURNING loan_id;",
                    (member_id, tgl_pinjam, jatuh_tempo),
                )
                loan_id = cur.fetchone()[0]

                # 5. Kunci tiap buku (Isolation), cek stok & duplikasi, insert detail, kurangi stok
                for book_id in book_ids:
                    cur.execute(
                        "SELECT title, available_copies FROM books WHERE book_id = %s FOR UPDATE;",
                        (book_id,),
                    )
                    row_b = cur.fetchone()
                    if not row_b:
                        raise ValueError(f"Buku ID {book_id} tidak ditemukan.")
                    if row_b[1] <= 0:
                        raise ValueError(f"Stok buku '{row_b[0]}' sedang habis.")

                    cur.execute(
                        """
                        SELECT COUNT(*) FROM loan_details ld
                        JOIN loans l ON l.loan_id = ld.loan_id
                        WHERE l.member_id = %s AND ld.book_id = %s AND ld.status = 'borrowed';
                        """,
                        (member_id, book_id),
                    )
                    if cur.fetchone()[0] > 0:
                        raise ValueError(f"Anggota sedang meminjam buku '{row_b[0]}' yang belum dikembalikan.")

                    cur.execute(
                        "INSERT INTO loan_details (loan_id, book_id, status) VALUES (%s, %s, 'borrowed');",
                        (loan_id, book_id),
                    )
                    cur.execute(
                        "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s;",
                        (book_id,),
                    )

            conn.commit()
            return loan_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def kembalikan_buku(self, loan_detail_id, return_date=None):
        """Transaksi ACID pengembalian: update status, tambah stok, hitung denda Strategy."""
        tgl_kembali = return_date or date.today()

        conn = self.db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT ld.book_id, ld.status, l.loan_date, l.due_date, c.name, c.fine_rate
                    FROM loan_details ld
                    JOIN loans l ON l.loan_id = ld.loan_id
                    JOIN books b ON b.book_id = ld.book_id
                    JOIN categories c ON c.category_id = b.category_id
                    WHERE ld.loan_detail_id = %s
                    FOR UPDATE OF ld;
                    """,
                    (loan_detail_id,),
                )
                row = cur.fetchone()
                if not row:
                    raise ValueError("Data peminjaman tidak ditemukan.")
                book_id, status, loan_date, due_date, nama_kategori, fine_rate = row

                if status == "returned":
                    raise ValueError("Buku ini sudah dikembalikan.")
                if tgl_kembali < loan_date:
                    raise ValueError("Tanggal kembali tidak boleh sebelum tanggal pinjam.")

                # Trigger trg_status_pinjam otomatis memperbarui loans.status jika semua kembali
                cur.execute(
                    "UPDATE loan_details SET status = 'returned', return_date = %s WHERE loan_detail_id = %s;",
                    (tgl_kembali, loan_detail_id),
                )
                cur.execute(
                    "UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s;",
                    (book_id,),
                )

                hari_telat = max((tgl_kembali - due_date).days, 0)
                total_denda = 0
                if hari_telat > 0:
                    strategi = pilih_strategi_denda(nama_kategori)
                    total_denda = strategi.hitung_denda(hari_telat, fine_rate)
                    if total_denda > 0:
                        cur.execute(
                            "INSERT INTO fines (loan_detail_id, days_late, amount, paid_status) VALUES (%s, %s, %s, 'unpaid');",
                            (loan_detail_id, hari_telat, total_denda),
                        )

            conn.commit()
            return {"hari_telat": hari_telat, "denda": total_denda}
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_active_loans(self):
        return self._query(
            """
            SELECT ld.loan_detail_id, l.loan_id, m.member_code, m.full_name,
                   b.title, c.name, l.loan_date, l.due_date
            FROM loan_details ld
            JOIN loans l ON l.loan_id = ld.loan_id
            JOIN members m ON m.member_id = l.member_id
            JOIN books b ON b.book_id = ld.book_id
            JOIN categories c ON c.category_id = b.category_id
            WHERE ld.status = 'borrowed'
            ORDER BY l.due_date ASC;
            """
        )

    def get_fines(self):
        return self._query(
            """
            SELECT f.fine_id, m.member_code, m.full_name, b.title,
                   f.days_late, f.amount, f.paid_status
            FROM fines f
            JOIN loan_details ld ON ld.loan_detail_id = f.loan_detail_id
            JOIN loans l ON l.loan_id = ld.loan_id
            JOIN members m ON m.member_id = l.member_id
            JOIN books b ON b.book_id = ld.book_id
            ORDER BY f.fine_id DESC;
            """
        )

    def bayar_denda(self, fine_id):
        affected = self._exec(
            "UPDATE fines SET paid_status = 'paid' WHERE fine_id = %s AND paid_status = 'unpaid';",
            (fine_id,),
        )
        if affected == 0:
            raise ValueError("Denda tidak ditemukan atau sudah lunas.")

    # ---------- 3 LAPORAN AGREGASI & SUBQUERY ----------
    def laporan_buku_terpopuler(self):
        return self._query(
            """
            SELECT b.title, c.name, COUNT(ld.book_id) AS total_dipinjam, b.available_copies
            FROM books b
            JOIN categories c ON c.category_id = b.category_id
            LEFT JOIN loan_details ld ON ld.book_id = b.book_id
            GROUP BY b.book_id, b.title, c.name, b.available_copies
            ORDER BY total_dipinjam DESC, b.title ASC;
            """
        )

    def laporan_per_bulan(self):
        return self._query(
            """
            SELECT TO_CHAR(l.loan_date, 'YYYY-MM') AS bulan,
                   COUNT(DISTINCT l.loan_id) AS jumlah_transaksi,
                   COUNT(ld.loan_detail_id) AS total_buku
            FROM loans l
            JOIN loan_details ld ON ld.loan_id = l.loan_id
            GROUP BY TO_CHAR(l.loan_date, 'YYYY-MM')
            ORDER BY bulan DESC;
            """
        )

    def laporan_anggota_aktif(self):
        return self._query(
            """
            SELECT m.member_code, m.full_name, COUNT(ld.loan_detail_id) AS total_pinjam
            FROM members m
            JOIN loans l ON l.member_id = m.member_id
            JOIN loan_details ld ON ld.loan_id = l.loan_id
            GROUP BY m.member_code, m.full_name
            HAVING COUNT(ld.loan_detail_id) > (
                SELECT AVG(jml) FROM (
                    SELECT COUNT(ld2.loan_detail_id) AS jml
                    FROM loans l2
                    JOIN loan_details ld2 ON ld2.loan_id = l2.loan_id
                    GROUP BY l2.member_id
                ) sub
            )
            ORDER BY total_pinjam DESC;
            """
        )
