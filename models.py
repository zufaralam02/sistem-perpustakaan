"""Model entitas (4 Pilar OOP) dan Strategy Pattern perhitungan denda."""

from abc import ABC, abstractmethod
from datetime import date, timedelta


class BaseModel(ABC):
    """Kelas abstrak dasar untuk seluruh entitas perpustakaan."""

    def __init__(self, id_entitas=None):
        self._id = id_entitas

    @property
    def id(self):
        return self._id

    @abstractmethod
    def validasi(self):
        """Setiap model turunan wajib memvalidasi datanya sendiri."""


class Category(BaseModel):
    def __init__(self, name, fine_rate=1000, category_id=None):
        super().__init__(category_id)
        self.__name = ""
        self.__fine_rate = 0
        self.name = name
        self.fine_rate = fine_rate

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        if not value or not value.strip():
            raise ValueError("Nama kategori tidak boleh kosong.")
        self.__name = value.strip()

    @property
    def fine_rate(self):
        return self.__fine_rate

    @fine_rate.setter
    def fine_rate(self, value):
        if int(value) < 0:
            raise ValueError("Tarif denda tidak boleh negatif.")
        self.__fine_rate = int(value)

    def validasi(self):
        if not self.__name:
            raise ValueError("Nama kategori wajib diisi.")


class Book(BaseModel):
    def __init__(self, isbn, title, author, category_id, total_copies, available_copies=None, book_id=None):
        super().__init__(book_id)
        self.__isbn = ""
        self.__title = ""
        self.__author = ""
        self.category_id = int(category_id)
        self.__total_copies = 0
        self.__available_copies = 0

        self.isbn = isbn
        self.title = title
        self.author = author
        self.total_copies = total_copies
        self.available_copies = total_copies if available_copies is None else available_copies

    @property
    def isbn(self):
        return self.__isbn

    @isbn.setter
    def isbn(self, value):
        if not value or not value.strip():
            raise ValueError("ISBN tidak boleh kosong.")
        self.__isbn = value.strip()

    @property
    def title(self):
        return self.__title

    @title.setter
    def title(self, value):
        if not value or not value.strip():
            raise ValueError("Judul buku tidak boleh kosong.")
        self.__title = value.strip()

    @property
    def author(self):
        return self.__author

    @author.setter
    def author(self, value):
        if not value or not value.strip():
            raise ValueError("Nama penulis tidak boleh kosong.")
        self.__author = value.strip()

    @property
    def total_copies(self):
        return self.__total_copies

    @total_copies.setter
    def total_copies(self, value):
        if int(value) < 0:
            raise ValueError("Total eksemplar tidak boleh negatif.")
        self.__total_copies = int(value)

    @property
    def available_copies(self):
        return self.__available_copies

    @available_copies.setter
    def available_copies(self, value):
        val = int(value)
        if val < 0 or val > self.__total_copies:
            raise ValueError("Stok tersedia harus antara 0 sampai total eksemplar.")
        self.__available_copies = val

    def validasi(self):
        if self.__available_copies > self.__total_copies:
            raise ValueError("Stok tersedia tidak boleh melebihi total eksemplar.")


class Member(BaseModel):
    def __init__(self, member_code, full_name, email, phone, status="active", member_id=None):
        super().__init__(member_id)
        self.__member_code = ""
        self.__full_name = ""
        self.__email = ""
        self.__phone = ""
        self.__status = "active"

        self.member_code = member_code
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.status = status

    @property
    def member_code(self):
        return self.__member_code

    @member_code.setter
    def member_code(self, value):
        if not value or not value.strip():
            raise ValueError("Kode anggota tidak boleh kosong.")
        self.__member_code = value.strip().upper()

    @property
    def full_name(self):
        return self.__full_name

    @full_name.setter
    def full_name(self, value):
        if not value or not value.strip():
            raise ValueError("Nama anggota tidak boleh kosong.")
        self.__full_name = value.strip()

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        val = (value or "").strip().lower()
        bagian = val.split("@")
        if (
            len(bagian) != 2
            or not bagian[0]
            or "." not in bagian[1]
            or bagian[1].startswith(".")
            or bagian[1].endswith(".")
            or " " in val
        ):
            raise ValueError("Format email tidak valid.")
        self.__email = val

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        if not value or len(value.strip()) < 8:
            raise ValueError("Nomor telepon minimal 8 digit.")
        self.__phone = value.strip()

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in ("active", "inactive"):
            raise ValueError("Status anggota harus 'active' atau 'inactive'.")
        self.__status = value

    def validasi(self):
        if not self.__member_code or not self.__full_name:
            raise ValueError("Kode dan nama anggota wajib diisi.")


class Loan(BaseModel):
    def __init__(self, member_id, loan_date=None, due_date=None, status="borrowed", loan_id=None):
        super().__init__(loan_id)
        self.member_id = int(member_id)
        self.loan_date = loan_date or date.today()
        self.due_date = due_date or (self.loan_date + timedelta(days=7))
        self.status = status
        self.validasi()

    def validasi(self):
        if self.due_date < self.loan_date:
            raise ValueError("Tanggal jatuh tempo tidak boleh sebelum tanggal pinjam.")


class LoanDetail(BaseModel):
    def __init__(self, loan_id, book_id, status="borrowed", return_date=None, loan_detail_id=None):
        super().__init__(loan_detail_id)
        self.loan_id = int(loan_id)
        self.book_id = int(book_id)
        self.status = status
        self.return_date = return_date
        self.validasi()

    def validasi(self):
        if self.status not in ("borrowed", "returned"):
            raise ValueError("Status detail harus 'borrowed' atau 'returned'.")


class Fine(BaseModel):
    def __init__(self, loan_detail_id, days_late, amount, paid_status="unpaid", fine_id=None):
        super().__init__(fine_id)
        self.loan_detail_id = int(loan_detail_id)
        self.days_late = int(days_late)
        self.amount = int(amount)
        self.paid_status = paid_status
        self.validasi()

    def validasi(self):
        if self.days_late <= 0 or self.amount <= 0:
            raise ValueError("Hari terlambat dan nominal denda harus > 0.")


# ==========================================================
# STRATEGY PATTERN & POLYMORPHISM: Perhitungan Denda
# ==========================================================
class DendaStrategy(ABC):
    @abstractmethod
    def hitung_denda(self, hari_telat, tarif_harian):
        """Menghitung nominal denda berdasarkan hari telat dan fine_rate kategori."""


class DendaReguler(DendaStrategy):
    """Tarif buku reguler: mengikuti fine_rate kategori (default Rp1.000/hari)."""

    def hitung_denda(self, hari_telat, tarif_harian=1000):
        return 0 if hari_telat <= 0 else hari_telat * int(tarif_harian)


class DendaReferensi(DendaStrategy):
    """Tarif buku referensi: mengikuti fine_rate kategori dengan batas minimal Rp2.000/hari."""

    def hitung_denda(self, hari_telat, tarif_harian=2000):
        return 0 if hari_telat <= 0 else hari_telat * max(int(tarif_harian), 2000)


def pilih_strategi_denda(nama_kategori):
    if "referensi" in (nama_kategori or "").lower():
        return DendaReferensi()
    return DendaReguler()
