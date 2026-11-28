"""Unit test untuk method kritis menggunakan modul unittest bawaan Python."""

import unittest
from datetime import date

from db import Database
from manager import PerpustakaanManager
from models import (
    Book,
    Category,
    DendaReferensi,
    DendaReguler,
    Fine,
    Loan,
    Member,
    pilih_strategi_denda,
)


class DummyCursor:
    def __init__(self, hasil_list):
        self.hasil_list = list(hasil_list)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def execute(self, sql, params=()):
        pass

    def fetchone(self):
        return self.hasil_list.pop(0) if self.hasil_list else None


class DummyConn:
    def __init__(self, hasil_list):
        self.hasil_list = hasil_list
        self.committed = False
        self.rolled_back = False

    def cursor(self):
        return DummyCursor(self.hasil_list)

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        pass


class DummyDB:
    def __init__(self, conn):
        self.conn = conn

    def connect(self):
        return self.conn


class TestSistemPerpustakaan(unittest.TestCase):
    # 1-5. Validasi Model & Enkapsulasi
    def test_category_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Category("   ", 1000)

    def test_book_stok_melebihi_total_ditolak(self):
        with self.assertRaises(ValueError):
            Book("978-1", "Clean Code", "Martin", 1, total_copies=2, available_copies=5)

    def test_member_email_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            Member("MEM-10", "Budi", "budi-tanpa-at", "08123456789")
        with self.assertRaises(ValueError):
            Member("MEM-11", "Budi", "budi@tanpadomain", "08123456789")

    def test_loan_jatuh_tempo_sebelum_pinjam_ditolak(self):
        with self.assertRaises(ValueError):
            Loan(1, loan_date=date(2026, 11, 20), due_date=date(2026, 11, 15))

    def test_fine_harus_positif(self):
        with self.assertRaises(ValueError):
            Fine(1, days_late=0, amount=0)

    # 6-8. Strategy Pattern & Polymorphism Denda
    def test_denda_reguler(self):
        self.assertEqual(DendaReguler().hitung_denda(3, 1000), 3000)
        self.assertEqual(DendaReguler().hitung_denda(3, 1500), 4500)
        self.assertEqual(DendaReguler().hitung_denda(3, 0), 0)
        self.assertEqual(DendaReguler().hitung_denda(0, 1000), 0)

    def test_denda_referensi(self):
        self.assertEqual(DendaReferensi().hitung_denda(3, 2000), 6000)
        self.assertEqual(DendaReferensi().hitung_denda(3, 2500), 7500)
        self.assertEqual(DendaReferensi().hitung_denda(3, 1000), 6000)

    def test_pilih_strategi_denda(self):
        self.assertIsInstance(pilih_strategi_denda("Referensi"), DendaReferensi)
        self.assertIsInstance(pilih_strategi_denda("Fiksi"), DendaReguler)

    # 9. Singleton Pattern Database
    def test_database_singleton(self):
        self.assertIs(Database.get_instance(), Database.get_instance())

    # 10-12. Transaksi ACID & ROLLBACK
    def test_pinjam_ditolak_jika_anggota_tidak_aktif(self):
        conn = DummyConn([("inactive",)])
        mgr = PerpustakaanManager(db=DummyDB(conn))
        with self.assertRaises(ValueError):
            mgr.pinjam_buku(5, [1])
        self.assertTrue(conn.rolled_back)
        self.assertFalse(conn.committed)

    def test_pinjam_rollback_saat_stok_habis(self):
        conn = DummyConn([("active",), (0,), (0,), (10,), ("Clean Code", 0)])
        mgr = PerpustakaanManager(db=DummyDB(conn))
        with self.assertRaises(ValueError):
            mgr.pinjam_buku(1, [1])
        self.assertTrue(conn.rolled_back)
        self.assertFalse(conn.committed)

    def test_pinjam_sukses_commit(self):
        # active -> 0 denda -> 0 aktif -> loan_id=11 -> stok 3 -> 0 duplikat aktif
        conn = DummyConn([("active",), (0,), (0,), (11,), ("Clean Code", 3), (0,)])
        mgr = PerpustakaanManager(db=DummyDB(conn))
        loan_id = mgr.pinjam_buku(1, [1])
        self.assertEqual(loan_id, 11)
        self.assertTrue(conn.committed)
        self.assertFalse(conn.rolled_back)


if __name__ == "__main__":
    unittest.main()
