"""Modul services: class Kamar dan KosService (pengolahan data kamar)."""

from kosan.validasi import validasi_kamar, validasi_pembayaran

# Kolom yang bisa diurutkan beserta fungsi lambda pengambil nilainya
KUNCI_URUT = {
    "nomor": lambda k: k.nomor,
    "tipe": lambda k: k.tipe,
    "harga": lambda k: k.harga,
    "penghuni": lambda k: k.penghuni.lower(),
    "no_hp": lambda k: k.no_hp,
    "dp": lambda k: k.dp,
    "pelunasan": lambda k: k.pelunasan,
    "sisa": lambda k: k.sisa,
    "pembayaran": lambda k: k.pembayaran,
}


class Kamar:
    """Satu data kamar kosan beserta penghuni dan pembayarannya."""

    def __init__(self, nomor, tipe, harga, penghuni="", no_hp="", dp=0, pelunasan=0):
        self.nomor = str(nomor).strip()
        self.tipe = tipe
        self.harga = validasi_kamar(nomor, tipe, harga)  # divalidasi dulu
        self.penghuni = str(penghuni).strip()
        self.no_hp, self.dp, self.pelunasan = validasi_pembayaran(
            self.harga, self.penghuni, no_hp, dp, pelunasan)

    @property
    def total_bayar(self):
        """Jumlah uang yang sudah dibayar = DP + pelunasan."""
        return self.dp + self.pelunasan

    @property
    def sisa(self):
        """Sisa tagihan = harga - total bayar."""
        return self.harga - self.total_bayar

    @property
    def status(self):
        """Kamar 'Terisi' kalau ada penghuni, selain itu 'Kosong'."""
        return "Terisi" if self.penghuni else "Kosong"

    @property
    def pembayaran(self):
        """Status pembayaran: Kosong / Belum Bayar / Belum Lunas / Lunas."""
        if not self.penghuni:
            return "Kosong"
        if self.total_bayar == 0:
            return "Belum Bayar"
        if self.sisa > 0:
            return "Belum Lunas"
        return "Lunas"


class KosService:
    """Mengelola daftar kamar: tambah, ubah, hapus, cari, urut, filter."""

    def __init__(self, daftar=None):
        self.daftar = daftar if daftar is not None else []

    def cari_nomor(self, nomor):
        """Cari satu kamar berdasarkan nomor (linear search). None jika tidak ada."""
        for kamar in self.daftar:
            if kamar.nomor == nomor:
                return kamar
        return None

    def tambah(self, kamar):
        """Tambah kamar baru. Nomor tidak boleh kembar."""
        if self.cari_nomor(kamar.nomor) is not None:
            raise ValueError("Nomor kamar sudah ada")
        self.daftar.append(kamar)

    def ubah(self, nomor, **data):
        """Ubah data kamar lewat keyword argument (**kwargs).

        Field yang boleh: tipe, harga, penghuni, no_hp, dp, pelunasan.
        Field yang tidak dikirim tetap memakai nilai lama.
        """
        lama = self.cari_nomor(nomor)
        if lama is None:
            raise ValueError("Kamar tidak ditemukan")
        baru = Kamar(
            nomor,
            data.get("tipe", lama.tipe),
            data.get("harga", lama.harga),
            data.get("penghuni", lama.penghuni),
            data.get("no_hp", lama.no_hp),
            data.get("dp", lama.dp),
            data.get("pelunasan", lama.pelunasan),
        )
        self.daftar[self.daftar.index(lama)] = baru

    def kosongkan(self, nomor):
        """Kosongkan kamar: hapus penghuni, nomor HP, DP, dan pelunasan."""
        self.ubah(nomor, penghuni="", no_hp="", dp=0, pelunasan=0)

    def hapus(self, nomor):
        """Hapus kamar berdasarkan nomor."""
        kamar = self.cari_nomor(nomor)
        if kamar is None:
            raise ValueError("Kamar tidak ditemukan")
        self.daftar.remove(kamar)

    def cari(self, kata, data=None):
        """Cari kata kunci di nomor, tipe, penghuni, no HP, dan status (linear search)."""
        if data is None:
            data = self.daftar
        kata = kata.lower().strip()
        return [
            k for k in data
            if kata in (f"{k.nomor} {k.tipe} {k.penghuni} {k.no_hp} "
                        f"{k.status} {k.pembayaran}").lower()
        ]

    def urutkan(self, kolom, turun=False, data=None):
        """Urutkan kamar berdasarkan kolom memakai sorted() + lambda."""
        if kolom not in KUNCI_URUT:
            raise ValueError("Kolom tidak dikenal: " + str(kolom))
        if data is None:
            data = self.daftar
        return sorted(data, key=KUNCI_URUT[kolom], reverse=turun)

    def filter_kamar(self, **kwargs):
        """Filter kamar. Syarat yang boleh dipakai: tipe, status, pembayaran, harga_maks."""
        hasil = []
        for kamar in self.daftar:
            if "tipe" in kwargs and kamar.tipe != kwargs["tipe"]:
                continue
            if "status" in kwargs and kamar.status != kwargs["status"]:
                continue
            if "pembayaran" in kwargs and kamar.pembayaran != kwargs["pembayaran"]:
                continue
            if "harga_maks" in kwargs and kamar.harga > kwargs["harga_maks"]:
                continue
            hasil.append(kamar)
        return hasil

    def total_harga(self, *args):
        """Jumlahkan harga (tagihan) dari sejumlah kamar (*args)."""
        return sum(kamar.harga for kamar in args)

    def total_bayar(self, *args):
        """Jumlahkan uang yang sudah dibayar dari sejumlah kamar (*args)."""
        return sum(kamar.total_bayar for kamar in args)