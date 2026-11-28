"""Aplikasi Desktop sistem-perpustakaan berbasis Tkinter standar (4 Tab)."""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from manager import PerpustakaanManager
from models import Book, Category, Member


class SistemPerpustakaanApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistem Perpustakaan - Peminjaman & Pengembalian Buku")
        self.geometry("1000x640")

        self.mgr = PerpustakaanManager()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._tab_buku_kategori()
        self._tab_anggota()
        self._tab_transaksi()
        self._tab_laporan()

        self.refresh_semua()

    def refresh_semua(self):
        self._load_kategori()
        self._load_buku()
        self._load_anggota()
        self._load_transaksi()
        self._load_laporan()

    # ==========================================================
    # TAB 1: BUKU & KATEGORI (CRUD LENGKAP)
    # ==========================================================
    def _tab_buku_kategori(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Buku & Kategori")

        sub = ttk.Notebook(tab)
        sub.pack(fill=tk.BOTH, expand=True)

        # --- Sub-tab Buku ---
        tbuku = ttk.Frame(sub, padding=8)
        sub.add(tbuku, text="Data Buku")

        bar = ttk.Frame(tbuku)
        bar.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(bar, text="Cari Buku:").pack(side=tk.LEFT)
        self.var_cari = tk.StringVar()
        e_cari = ttk.Entry(bar, textvariable=self.var_cari, width=28)
        e_cari.pack(side=tk.LEFT, padx=6)
        e_cari.bind("<Return>", lambda _e: self._load_buku())
        ttk.Button(bar, text="Cari", command=self._load_buku).pack(side=tk.LEFT)
        ttk.Button(bar, text="Refresh", command=self.refresh_semua).pack(side=tk.RIGHT)

        cols = ("id", "isbn", "judul", "penulis", "kategori", "stok")
        self.tree_buku = ttk.Treeview(tbuku, columns=cols, show="headings", height=11)
        for c, lbl, w in [("id", "ID", 45), ("isbn", "ISBN", 125), ("judul", "Judul", 250), ("penulis", "Penulis", 160), ("kategori", "Kategori", 110), ("stok", "Tersedia/Total", 105)]:
            self.tree_buku.heading(c, text=lbl)
            self.tree_buku.column(c, width=w)
        self.tree_buku.pack(fill=tk.BOTH, expand=True)
        self.tree_buku.bind("<<TreeviewSelect>>", self._pilih_buku)

        fb = ttk.LabelFrame(tbuku, text="Form Buku", padding=8)
        fb.pack(fill=tk.X, pady=(8, 0))
        self.sel_book_id = None
        self.v_isbn = tk.StringVar()
        self.v_judul = tk.StringVar()
        self.v_penulis = tk.StringVar()
        self.v_kat = tk.StringVar()
        self.v_total = tk.StringVar(value="1")
        self.v_avail = tk.StringVar(value="1")

        ttk.Label(fb, text="ISBN").grid(row=0, column=0, sticky=tk.W, padx=4)
        ttk.Entry(fb, textvariable=self.v_isbn, width=18).grid(row=0, column=1, padx=4, pady=2)
        ttk.Label(fb, text="Judul").grid(row=0, column=2, sticky=tk.W, padx=4)
        ttk.Entry(fb, textvariable=self.v_judul, width=28).grid(row=0, column=3, padx=4, pady=2)
        ttk.Label(fb, text="Penulis").grid(row=0, column=4, sticky=tk.W, padx=4)
        ttk.Entry(fb, textvariable=self.v_penulis, width=20).grid(row=0, column=5, padx=4, pady=2)

        ttk.Label(fb, text="Kategori").grid(row=1, column=0, sticky=tk.W, padx=4)
        self.cb_kat = ttk.Combobox(fb, textvariable=self.v_kat, state="readonly", width=18)
        self.cb_kat.grid(row=1, column=1, padx=4, pady=2)
        ttk.Label(fb, text="Total").grid(row=1, column=2, sticky=tk.W, padx=4)
        ttk.Entry(fb, textvariable=self.v_total, width=10).grid(row=1, column=3, sticky=tk.W, padx=4, pady=2)
        ttk.Label(fb, text="Tersedia").grid(row=1, column=4, sticky=tk.W, padx=4)
        ttk.Entry(fb, textvariable=self.v_avail, width=10).grid(row=1, column=5, sticky=tk.W, padx=4, pady=2)

        btns = ttk.Frame(fb)
        btns.grid(row=2, column=0, columnspan=6, sticky=tk.W, pady=(6, 0))
        ttk.Button(btns, text="Tambah", command=self._tambah_buku).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Ubah", command=self._ubah_buku).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Hapus", command=self._hapus_buku).pack(side=tk.LEFT, padx=3)

        # --- Sub-tab Kategori (CRUD Lengkap) ---
        tkat = ttk.Frame(sub, padding=8)
        sub.add(tkat, text="Data Kategori")

        self.tree_kat = ttk.Treeview(tkat, columns=("id", "nama", "tarif"), show="headings", height=11)
        for c, lbl, w in [("id", "ID", 60), ("nama", "Nama Kategori", 260), ("tarif", "Denda / Hari", 150)]:
            self.tree_kat.heading(c, text=lbl)
            self.tree_kat.column(c, width=w)
        self.tree_kat.pack(fill=tk.BOTH, expand=True)
        self.tree_kat.bind("<<TreeviewSelect>>", self._pilih_kategori)

        fk = ttk.LabelFrame(tkat, text="Form Kategori", padding=8)
        fk.pack(fill=tk.X, pady=(8, 0))
        self.sel_cat_id = None
        self.vk_nama = tk.StringVar()
        self.vk_tarif = tk.StringVar(value="1000")

        ttk.Label(fk, text="Nama Kategori:").pack(side=tk.LEFT, padx=4)
        ttk.Entry(fk, textvariable=self.vk_nama, width=24).pack(side=tk.LEFT, padx=4)
        ttk.Label(fk, text="Tarif Denda/Hari (Rp):").pack(side=tk.LEFT, padx=4)
        ttk.Entry(fk, textvariable=self.vk_tarif, width=12).pack(side=tk.LEFT, padx=4)
        ttk.Button(fk, text="Tambah", command=self._tambah_kategori).pack(side=tk.LEFT, padx=3)
        ttk.Button(fk, text="Ubah", command=self._ubah_kategori).pack(side=tk.LEFT, padx=3)
        ttk.Button(fk, text="Hapus", command=self._hapus_kategori).pack(side=tk.LEFT, padx=3)

    def _load_kategori(self):
        self.sel_cat_id = None
        self._cat_rows = self.mgr.get_categories()
        self.tree_kat.delete(*self.tree_kat.get_children())
        labels = []
        for c in self._cat_rows:
            self.tree_kat.insert("", tk.END, iid=str(c[0]), values=(c[0], c[1], f"Rp{c[2]:,}"))
            labels.append(f"{c[0]} - {c[1]}")
        self.cb_kat["values"] = labels
        if labels and self.v_kat.get() not in labels:
            self.v_kat.set(labels[0])
        elif not labels:
            self.v_kat.set("")

    def _pilih_kategori(self, _e):
        sel = self.tree_kat.selection()
        if not sel:
            return
        cid = int(sel[0])
        row = next((c for c in self._cat_rows if c[0] == cid), None)
        if row:
            self.sel_cat_id = row[0]
            self.vk_nama.set(row[1])
            self.vk_tarif.set(str(row[2]))

    def _tambah_kategori(self):
        try:
            tarif = int(self.vk_tarif.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Tarif denda harus angka bulat.")
            return
        try:
            self.mgr.add_category(Category(self.vk_nama.get(), tarif))
            self.vk_nama.set("")
            self.vk_tarif.set("1000")
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Kategori ditambahkan.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _ubah_kategori(self):
        if not self.sel_cat_id:
            messagebox.showwarning("Info", "Pilih kategori dari tabel dulu.")
            return
        try:
            tarif = int(self.vk_tarif.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Tarif denda harus angka bulat.")
            return
        try:
            self.mgr.update_category(Category(self.vk_nama.get(), tarif, category_id=self.sel_cat_id))
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Kategori diperbarui.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _hapus_kategori(self):
        if not self.sel_cat_id:
            messagebox.showwarning("Info", "Pilih kategori dari tabel dulu.")
            return
        try:
            self.mgr.delete_category(self.sel_cat_id)
            self.sel_cat_id = None
            self.vk_nama.set("")
            self.vk_tarif.set("1000")
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Kategori dihapus.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _load_buku(self):
        self.sel_book_id = None
        self._book_rows = self.mgr.get_books(self.var_cari.get())
        self.tree_buku.delete(*self.tree_buku.get_children())
        for r in self._book_rows:
            self.tree_buku.insert("", tk.END, iid=str(r[0]), values=(r[0], r[1], r[2], r[3], r[4], f"{r[5]}/{r[6]}"))

    def _pilih_buku(self, _e):
        sel = self.tree_buku.selection()
        if not sel:
            return
        bid = int(sel[0])
        row = next((r for r in self._book_rows if r[0] == bid), None)
        if row:
            self.sel_book_id = row[0]
            self.v_isbn.set(row[1])
            self.v_judul.set(row[2])
            self.v_penulis.set(row[3])
            self.v_avail.set(str(row[5]))
            self.v_total.set(str(row[6]))
            for lbl in self.cb_kat["values"]:
                if lbl.startswith(f"{row[7]} - "):
                    self.v_kat.set(lbl)
                    break

    def _reset_form_buku(self):
        self.sel_book_id = None
        self.v_isbn.set("")
        self.v_judul.set("")
        self.v_penulis.set("")
        self.v_total.set("1")
        self.v_avail.set("1")

    def _tambah_buku(self):
        if not self.v_kat.get():
            messagebox.showerror("Error", "Pilih kategori buku terlebih dahulu.")
            return
        try:
            cat_id = int(self.v_kat.get().split(" - ")[0])
            total = int(self.v_total.get().strip())
            avail = int(self.v_avail.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Total dan stok tersedia harus berupa angka.")
            return
        try:
            self.mgr.add_book(Book(self.v_isbn.get(), self.v_judul.get(), self.v_penulis.get(), cat_id, total, avail))
            self._reset_form_buku()
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Buku ditambahkan.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _ubah_buku(self):
        if not self.sel_book_id:
            messagebox.showwarning("Info", "Pilih buku dari tabel dulu.")
            return
        if not self.v_kat.get():
            messagebox.showerror("Error", "Pilih kategori buku terlebih dahulu.")
            return
        try:
            cat_id = int(self.v_kat.get().split(" - ")[0])
            total = int(self.v_total.get().strip())
            avail = int(self.v_avail.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Total dan stok tersedia harus berupa angka.")
            return
        try:
            self.mgr.update_book(
                Book(self.v_isbn.get(), self.v_judul.get(), self.v_penulis.get(), cat_id, total, avail, book_id=self.sel_book_id)
            )
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Data buku diperbarui.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _hapus_buku(self):
        if not self.sel_book_id:
            messagebox.showwarning("Info", "Pilih buku dari tabel dulu.")
            return
        try:
            self.mgr.delete_book(self.sel_book_id)
            self._reset_form_buku()
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Buku dihapus.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    # ==========================================================
    # TAB 2: ANGGOTA & RIWAYAT
    # ==========================================================
    def _tab_anggota(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="Anggota")

        cols = ("id", "kode", "nama", "email", "telp", "status")
        self.tree_anggota = ttk.Treeview(tab, columns=cols, show="headings", height=12)
        for c, lbl, w in [("id", "ID", 45), ("kode", "Kode", 90), ("nama", "Nama Lengkap", 210), ("email", "Email", 190), ("telp", "Telepon", 120), ("status", "Status", 80)]:
            self.tree_anggota.heading(c, text=lbl)
            self.tree_anggota.column(c, width=w)
        self.tree_anggota.pack(fill=tk.BOTH, expand=True)
        self.tree_anggota.bind("<<TreeviewSelect>>", self._pilih_anggota)

        form = ttk.LabelFrame(tab, text="Form Anggota", padding=8)
        form.pack(fill=tk.X, pady=(8, 0))
        self.sel_member_id = None
        self.vm_kode = tk.StringVar()
        self.vm_nama = tk.StringVar()
        self.vm_email = tk.StringVar()
        self.vm_telp = tk.StringVar()
        self.vm_status = tk.StringVar(value="active")

        ttk.Label(form, text="Kode").grid(row=0, column=0, padx=4, sticky=tk.W)
        ttk.Entry(form, textvariable=self.vm_kode, width=15).grid(row=0, column=1, padx=4, pady=2)
        ttk.Label(form, text="Nama").grid(row=0, column=2, padx=4, sticky=tk.W)
        ttk.Entry(form, textvariable=self.vm_nama, width=25).grid(row=0, column=3, padx=4, pady=2)
        ttk.Label(form, text="Status").grid(row=0, column=4, padx=4, sticky=tk.W)
        ttk.Combobox(form, textvariable=self.vm_status, values=["active", "inactive"], state="readonly", width=12).grid(row=0, column=5, padx=4, pady=2)

        ttk.Label(form, text="Email").grid(row=1, column=0, padx=4, sticky=tk.W)
        ttk.Entry(form, textvariable=self.vm_email, width=22).grid(row=1, column=1, padx=4, pady=2)
        ttk.Label(form, text="Telepon").grid(row=1, column=2, padx=4, sticky=tk.W)
        ttk.Entry(form, textvariable=self.vm_telp, width=20).grid(row=1, column=3, padx=4, pady=2)

        btns = ttk.Frame(form)
        btns.grid(row=2, column=0, columnspan=6, sticky=tk.W, pady=(6, 0))
        ttk.Button(btns, text="Tambah", command=self._tambah_anggota).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Ubah", command=self._ubah_anggota).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Hapus", command=self._hapus_anggota).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Lihat Riwayat Peminjaman", command=self._lihat_riwayat).pack(side=tk.LEFT, padx=14)

    def _load_anggota(self):
        self.sel_member_id = None
        self._member_rows = self.mgr.get_members()
        self.tree_anggota.delete(*self.tree_anggota.get_children())
        for r in self._member_rows:
            self.tree_anggota.insert("", tk.END, iid=str(r[0]), values=r)

    def _pilih_anggota(self, _e):
        sel = self.tree_anggota.selection()
        if not sel:
            return
        mid = int(sel[0])
        row = next((r for r in self._member_rows if r[0] == mid), None)
        if row:
            self.sel_member_id = row[0]
            self.vm_kode.set(row[1])
            self.vm_nama.set(row[2])
            self.vm_email.set(row[3])
            self.vm_telp.set(row[4])
            self.vm_status.set(row[5])

    def _reset_form_anggota(self):
        self.sel_member_id = None
        self.vm_kode.set("")
        self.vm_nama.set("")
        self.vm_email.set("")
        self.vm_telp.set("")
        self.vm_status.set("active")

    def _tambah_anggota(self):
        try:
            self.mgr.add_member(Member(self.vm_kode.get(), self.vm_nama.get(), self.vm_email.get(), self.vm_telp.get(), self.vm_status.get()))
            self._reset_form_anggota()
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Anggota ditambahkan.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _ubah_anggota(self):
        if not self.sel_member_id:
            messagebox.showwarning("Info", "Pilih anggota dari tabel dulu.")
            return
        try:
            self.mgr.update_member(
                Member(self.vm_kode.get(), self.vm_nama.get(), self.vm_email.get(), self.vm_telp.get(), self.vm_status.get(), member_id=self.sel_member_id)
            )
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Data anggota diperbarui.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _hapus_anggota(self):
        if not self.sel_member_id:
            messagebox.showwarning("Info", "Pilih anggota dari tabel dulu.")
            return
        try:
            self.mgr.delete_member(self.sel_member_id)
            self._reset_form_anggota()
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Anggota dihapus.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _lihat_riwayat(self):
        if not self.sel_member_id:
            messagebox.showwarning("Info", "Pilih anggota terlebih dahulu.")
            return
        rows = self.mgr.get_member_history(self.sel_member_id)
        win = tk.Toplevel(self)
        win.title("Riwayat Peminjaman Anggota")
        win.geometry("760x320")
        cols = ("loan", "buku", "pinjam", "tempo", "kembali", "status", "denda", "bayar")
        t = ttk.Treeview(win, columns=cols, show="headings")
        for c, lbl, w in [("loan", "Loan", 50), ("buku", "Judul Buku", 190), ("pinjam", "Pinjam", 85), ("tempo", "Jatuh Tempo", 85), ("kembali", "Kembali", 85), ("status", "Status", 75), ("denda", "Denda", 80), ("bayar", "Bayar", 70)]:
            t.heading(c, text=lbl)
            t.column(c, width=w)
        for r in rows:
            t.insert("", tk.END, values=(r[0], r[1], r[2], r[3], r[4] or "-", r[5], f"Rp{r[6]:,}", r[7]))
        t.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    # ==========================================================
    # TAB 3: PINJAM, KEMBALI & DENDA (ACID)
    # ==========================================================
    def _tab_transaksi(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="Pinjam & Kembali")

        fp = ttk.LabelFrame(tab, text="Peminjaman Buku Baru (Transaksi ACID)", padding=8)
        fp.pack(fill=tk.X, pady=(0, 8))
        self.vt_member = tk.StringVar()
        self.vt_buku = tk.StringVar()
        ttk.Label(fp, text="Anggota:").pack(side=tk.LEFT, padx=4)
        self.cb_t_member = ttk.Combobox(fp, textvariable=self.vt_member, state="readonly", width=30)
        self.cb_t_member.pack(side=tk.LEFT, padx=4)
        ttk.Label(fp, text="Buku:").pack(side=tk.LEFT, padx=4)
        self.cb_t_buku = ttk.Combobox(fp, textvariable=self.vt_buku, state="readonly", width=32)
        self.cb_t_buku.pack(side=tk.LEFT, padx=4)
        ttk.Button(fp, text="Pinjam Buku", command=self._proses_pinjam).pack(side=tk.LEFT, padx=6)

        fa = ttk.LabelFrame(tab, text="Buku Sedang Dipinjam", padding=8)
        fa.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        bar = ttk.Frame(fa)
        bar.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(bar, text="Tgl Kembali (YYYY-MM-DD):").pack(side=tk.LEFT)
        self.vt_tgl = tk.StringVar(value=str(date.today()))
        ttk.Entry(bar, textvariable=self.vt_tgl, width=12).pack(side=tk.LEFT, padx=6)
        ttk.Button(bar, text="Proses Pengembalian", command=self._proses_kembali).pack(side=tk.LEFT)

        cols = ("detail_id", "loan_id", "kode", "anggota", "buku", "kategori", "pinjam", "tempo")
        self.tree_aktif = ttk.Treeview(fa, columns=cols, show="headings", height=6)
        for c, lbl, w in [("detail_id", "ID", 45), ("loan_id", "Loan", 50), ("kode", "Kode", 80), ("anggota", "Anggota", 160), ("buku", "Judul Buku", 200), ("kategori", "Kategori", 95), ("pinjam", "Pinjam", 85), ("tempo", "Jatuh Tempo", 85)]:
            self.tree_aktif.heading(c, text=lbl)
            self.tree_aktif.column(c, width=w)
        self.tree_aktif.pack(fill=tk.BOTH, expand=True)

        fd = ttk.LabelFrame(tab, text="Daftar Denda Keterlambatan", padding=8)
        fd.pack(fill=tk.BOTH, expand=True)
        ttk.Button(fd, text="Tandai Denda Lunas", command=self._bayar_denda).pack(anchor=tk.W, pady=(0, 4))
        dcols = ("id", "kode", "anggota", "buku", "telat", "denda", "status")
        self.tree_denda = ttk.Treeview(fd, columns=dcols, show="headings", height=5)
        for c, lbl, w in [("id", "ID", 45), ("kode", "Kode", 80), ("anggota", "Anggota", 170), ("buku", "Buku", 210), ("telat", "Telat (hr)", 75), ("denda", "Denda", 90), ("status", "Status", 80)]:
            self.tree_denda.heading(c, text=lbl)
            self.tree_denda.column(c, width=w)
        self.tree_denda.pack(fill=tk.BOTH, expand=True)

    def _load_transaksi(self):
        members = self.mgr.get_members()
        m_labels = [f"{m[0]} | {m[1]} - {m[2]} ({m[5]})" for m in members]
        self.cb_t_member["values"] = m_labels
        if m_labels and self.vt_member.get() not in m_labels:
            self.vt_member.set(m_labels[0])
        elif not m_labels:
            self.vt_member.set("")

        books = self.mgr.get_books()
        b_labels = [f"{b[0]} | {b[2]} (Stok: {b[5]})" for b in books]
        self.cb_t_buku["values"] = b_labels
        if b_labels and self.vt_buku.get() not in b_labels:
            self.vt_buku.set(b_labels[0])
        elif not b_labels:
            self.vt_buku.set("")

        self.tree_aktif.delete(*self.tree_aktif.get_children())
        for r in self.mgr.get_active_loans():
            self.tree_aktif.insert("", tk.END, iid=str(r[0]), values=r)

        self.tree_denda.delete(*self.tree_denda.get_children())
        for r in self.mgr.get_fines():
            self.tree_denda.insert("", tk.END, iid=str(r[0]), values=(r[0], r[1], r[2], r[3], r[4], f"Rp{r[5]:,}", r[6]))

    def _proses_pinjam(self):
        if not self.vt_member.get() or not self.vt_buku.get():
            messagebox.showwarning("Info", "Pilih anggota dan buku terlebih dahulu.")
            return
        try:
            member_id = int(self.vt_member.get().split(" | ")[0])
            book_id = int(self.vt_buku.get().split(" | ")[0])
            loan_id = self.mgr.pinjam_buku(member_id, [book_id])
            self.refresh_semua()
            messagebox.showinfo("Berhasil", f"Peminjaman #{loan_id} berhasil dicatat.")
        except Exception as exc:
            messagebox.showerror("Transaksi Dibatalkan (ROLLBACK)", str(exc))

    def _proses_kembali(self):
        sel = self.tree_aktif.selection()
        if not sel:
            messagebox.showwarning("Info", "Pilih buku yang akan dikembalikan.")
            return
        try:
            tgl = date.fromisoformat(self.vt_tgl.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Format tanggal harus YYYY-MM-DD.")
            return
        try:
            hasil = self.mgr.kembalikan_buku(int(sel[0]), tgl)
            self.refresh_semua()
            messagebox.showinfo(
                "Berhasil",
                f"Buku dikembalikan.\nTelat: {hasil['hari_telat']} hari | Denda: Rp{hasil['denda']:,}",
            )
        except Exception as exc:
            messagebox.showerror("Gagal Pengembalian", str(exc))

    def _bayar_denda(self):
        sel = self.tree_denda.selection()
        if not sel:
            messagebox.showwarning("Info", "Pilih denda dari tabel dulu.")
            return
        try:
            self.mgr.bayar_denda(int(sel[0]))
            self.refresh_semua()
            messagebox.showinfo("Sukses", "Denda ditandai lunas.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    # ==========================================================
    # TAB 4: LAPORAN AGREGASI
    # ==========================================================
    def _tab_laporan(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="Laporan")

        bar = ttk.Frame(tab)
        bar.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(bar, text="Jenis Laporan:").pack(side=tk.LEFT)
        self.v_lap = tk.StringVar(value="Buku Terpopuler")
        cb = ttk.Combobox(
            bar,
            textvariable=self.v_lap,
            values=["Buku Terpopuler", "Peminjaman per Bulan", "Anggota Aktif di Atas Rata-Rata"],
            state="readonly",
            width=34,
        )
        cb.pack(side=tk.LEFT, padx=6)
        cb.bind("<<ComboboxSelected>>", lambda _e: self._load_laporan())
        ttk.Button(bar, text="Muat Ulang", command=self._load_laporan).pack(side=tk.LEFT)

        self.tree_lap = ttk.Treeview(tab, show="headings", height=18)
        self.tree_lap.pack(fill=tk.BOTH, expand=True)

    def _load_laporan(self):
        pilihan = self.v_lap.get()
        if pilihan == "Buku Terpopuler":
            headers = ("Judul Buku", "Kategori", "Total Dipinjam", "Stok Tersedia")
            rows = self.mgr.laporan_buku_terpopuler()
        elif pilihan == "Peminjaman per Bulan":
            headers = ("Bulan", "Jumlah Transaksi", "Total Buku Dipinjam")
            rows = self.mgr.laporan_per_bulan()
        else:
            headers = ("Kode Anggota", "Nama Lengkap", "Total Buku Dipinjam")
            rows = self.mgr.laporan_anggota_aktif()

        self.tree_lap.delete(*self.tree_lap.get_children())
        self.tree_lap["columns"] = headers
        for h in headers:
            self.tree_lap.heading(h, text=h)
            self.tree_lap.column(h, width=210)
        for r in rows:
            self.tree_lap.insert("", tk.END, values=r)


if __name__ == "__main__":
    try:
        app = SistemPerpustakaanApp()
        app.mainloop()
    except Exception as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Gagal Membuka Aplikasi", f"Periksa koneksi PostgreSQL & file .env.\n\n{exc}")
        root.destroy()
