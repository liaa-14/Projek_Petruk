"""Modul ui: tampilan GUI aplikasi memakai tkinter."""

import tkinter as tk
from tkinter import messagebox, ttk

from kosan.services import Kamar
from kosan.validasi import TIPE_VALID

# Kolom tabel: nama kolom -> (judul, lebar)
KOLOM = {
    "nomor": ("Nomor", 60),
    "tipe": ("Tipe", 70),
    "harga": ("Harga", 85),
    "penghuni": ("Penghuni", 100),
    "no_hp": ("No HP", 110),
    "dp": ("DP", 80),
    "pelunasan": ("Pelunasan", 85),
    "sisa": ("Sisa", 80),
    "pembayaran": ("Pembayaran", 100),
}
PILIHAN_BAYAR = ["Semua", "Kosong", "Belum Bayar", "Belum Lunas", "Lunas"]


class AplikasiKosan:
    """Jendela utama: tabel kamar, cari, urut, filter, dan form isian."""

    def __init__(self, root, service, penyimpanan):
        self.root = root
        self.service = service
        self.penyimpanan = penyimpanan
        self.kolom_urut = "nomor"  # kolom yang sedang dipakai untuk urut
        self.turun = False

        root.title("Data Kosan")
        self.buat_bagian_atas()
        self.buat_tabel()
        self.buat_form()
        self.label_total = ttk.Label(root)
        self.label_total.pack(anchor="w", padx=10, pady=(0, 8))
        self.tampilkan()

    # ---------- penyusunan tampilan ----------
    def buat_bagian_atas(self):
        """Kotak cari dan filter tipe/pembayaran."""
        frame = ttk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=8)

        ttk.Label(frame, text="Cari:").pack(side="left")
        self.var_cari = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=self.var_cari, width=20)
        entry.pack(side="left", padx=5)
        entry.bind("<KeyRelease>", lambda e: self.tampilkan())  # cari saat mengetik

        ttk.Label(frame, text="Tipe:").pack(side="left", padx=(15, 0))
        self.var_tipe = tk.StringVar(value="Semua")
        self.buat_combo(frame, self.var_tipe, ["Semua", *TIPE_VALID], 9)

        ttk.Label(frame, text="Pembayaran:").pack(side="left", padx=(15, 0))
        self.var_bayar = tk.StringVar(value="Semua")
        self.buat_combo(frame, self.var_bayar, PILIHAN_BAYAR, 12)

    def buat_combo(self, induk, variabel, nilai, lebar):
        """Combobox pilihan yang langsung memperbarui tabel."""
        combo = ttk.Combobox(induk, textvariable=variabel, values=nilai,
                             width=lebar, state="readonly")
        combo.pack(side="left", padx=5)
        combo.bind("<<ComboboxSelected>>", lambda e: self.tampilkan())

    def buat_tabel(self):
        """Tabel data kamar; klik judul kolom untuk mengurutkan."""
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10)

        self.tabel = ttk.Treeview(frame, columns=list(KOLOM), show="headings", height=10)
        for kol, (judul, lebar) in KOLOM.items():
            self.tabel.heading(kol, text=judul, command=lambda c=kol: self.urut_kolom(c))
            self.tabel.column(kol, width=lebar, anchor="center")
        self.tabel.pack(side="left", fill="both", expand=True)
        self.tabel.bind("<<TreeviewSelect>>", self.isi_form)

        scroll = ttk.Scrollbar(frame, command=self.tabel.yview)
        scroll.pack(side="right", fill="y")
        self.tabel.configure(yscrollcommand=scroll.set)

        ttk.Label(self.root, text="Klik judul kolom untuk mengurutkan.").pack(
            anchor="w", padx=10)

    def buat_form(self):
        """Form isian kamar, penghuni, pembayaran, dan tombol aksi."""
        frame = ttk.LabelFrame(self.root, text="Data Kamar dan Penghuni")
        frame.pack(fill="x", padx=10, pady=8)

        self.var_nomor = tk.StringVar()
        self.var_form_tipe = tk.StringVar(value=TIPE_VALID[0])
        self.var_harga = tk.StringVar()
        self.var_penghuni = tk.StringVar()
        self.var_hp = tk.StringVar()
        self.var_dp = tk.StringVar()
        self.var_pelunasan = tk.StringVar()

        self.isian(frame, "Nomor", self.var_nomor, 0, 0)
        ttk.Label(frame, text="Tipe").grid(row=0, column=2, padx=5)
        ttk.Combobox(frame, textvariable=self.var_form_tipe, values=TIPE_VALID,
                     width=9, state="readonly").grid(row=0, column=3, padx=5)
        self.isian(frame, "Harga", self.var_harga, 0, 4)
        self.isian(frame, "Penghuni", self.var_penghuni, 1, 0)
        self.isian(frame, "No HP", self.var_hp, 1, 2)
        self.isian(frame, "DP", self.var_dp, 2, 0)
        self.isian(frame, "Pelunasan", self.var_pelunasan, 2, 2)

        tombol = ttk.Frame(frame)
        tombol.grid(row=2, column=4, columnspan=2, sticky="e", pady=3)
        for teks, aksi in (("Tambah", self.tambah), ("Ubah", self.ubah),
                           ("Kosongkan", self.kosongkan), ("Hapus", self.hapus)):
            ttk.Button(tombol, text=teks, width=9, command=aksi).pack(side="left", padx=2)

    def isian(self, frame, teks, variabel, baris, kolom):
        """Satu pasang label + kotak isian di form."""
        ttk.Label(frame, text=teks).grid(row=baris, column=kolom, padx=5, pady=3)
        ttk.Entry(frame, textvariable=variabel, width=14).grid(
            row=baris, column=kolom + 1, padx=5)

    # ---------- menampilkan data ----------
    def tampilkan(self):
        """Isi tabel: filter -> cari -> urutkan, lalu hitung ringkasan."""
        kriteria = {}
        if self.var_tipe.get() != "Semua":
            kriteria["tipe"] = self.var_tipe.get()
        if self.var_bayar.get() != "Semua":
            kriteria["pembayaran"] = self.var_bayar.get()

        data = self.service.filter_kamar(**kriteria)
        data = self.service.cari(self.var_cari.get(), data)
        data = self.service.urutkan(self.kolom_urut, self.turun, data)

        self.tabel.delete(*self.tabel.get_children())
        for k in data:
            if k.penghuni:
                bayar = (k.dp, k.pelunasan, k.sisa)
            else:
                bayar = ("-", "-", "-")  # kamar kosong belum ada tagihan
            self.tabel.insert("", "end", iid=k.nomor, values=(
                k.nomor, k.tipe, k.harga, k.penghuni, k.no_hp, *bayar, k.pembayaran))

        terisi = self.service.filter_kamar(status="Terisi")
        dibayar = self.service.total_bayar(*terisi)
        kurang = self.service.total_harga(*terisi) - dibayar
        self.label_total.config(
            text=f"Ditampilkan {len(data)} dari {len(self.service.daftar)} kamar | "
                 f"Terisi: {len(terisi)} | Sudah dibayar: Rp {dibayar:,} | "
                 f"Belum dibayar: Rp {kurang:,}")

    def urut_kolom(self, kolom):
        """Klik kolom yang sama = balik arah urutan."""
        if kolom == self.kolom_urut:
            self.turun = not self.turun
        else:
            self.kolom_urut, self.turun = kolom, False
        self.tampilkan()

    def isi_form(self, event=None):
        """Salin baris yang dipilih di tabel ke form."""
        pilih = self.tabel.selection()
        if not pilih:
            return
        k = self.service.cari_nomor(pilih[0])
        self.var_nomor.set(k.nomor)
        self.var_form_tipe.set(k.tipe)
        self.var_harga.set(k.harga)
        self.var_penghuni.set(k.penghuni)
        self.var_hp.set(k.no_hp)
        self.var_dp.set(k.dp)
        self.var_pelunasan.set(k.pelunasan)

    # ---------- aksi tombol ----------
    def jalankan(self, aksi):
        """Jalankan aksi, simpan ke file, dan tampilkan pesan kalau input salah."""
        try:
            aksi()
            self.penyimpanan.simpan(self.service.daftar)
            self.tampilkan()
        except ValueError as galat:
            messagebox.showerror("Input tidak valid", str(galat))

    def tambah(self):
        self.jalankan(lambda: self.service.tambah(Kamar(
            self.var_nomor.get(), self.var_form_tipe.get(), self.var_harga.get(),
            self.var_penghuni.get(), self.var_hp.get(),
            self.var_dp.get(), self.var_pelunasan.get())))

    def ubah(self):
        self.jalankan(lambda: self.service.ubah(
            self.var_nomor.get().strip(), tipe=self.var_form_tipe.get(),
            harga=self.var_harga.get(), penghuni=self.var_penghuni.get(),
            no_hp=self.var_hp.get(), dp=self.var_dp.get(),
            pelunasan=self.var_pelunasan.get()))

    def kosongkan(self):
        nomor = self.var_nomor.get().strip()
        if messagebox.askyesno("Kosongkan", f"Kosongkan kamar {nomor}?"):
            self.jalankan(lambda: self.service.kosongkan(nomor))

    def hapus(self):
        nomor = self.var_nomor.get().strip()
        if messagebox.askyesno("Hapus", f"Hapus kamar {nomor}?"):
            self.jalankan(lambda: self.service.hapus(nomor))