"""Unit test untuk logika data (tanpa UI). Jalankan: python -m unittest -v"""

import os
import tempfile
import unittest

from kosan.services import Kamar, KosService
from kosan.storage import PenyimpananCSV


class UjiService(unittest.TestCase):
    """Menguji validasi, cari, urut, filter, dan total."""

    def setUp(self):
        # 3 data contoh yang dibuat ulang sebelum tiap tes
        self.layanan = KosService([
            Kamar("101", "Standar", 600000, "Budi", "081234567801", 200000, 400000),
            Kamar("102", "AC", 900000),
            Kamar("103", "AC", 800000, "Siti", "081234567802", 300000),
        ])

    def test_validasi_kamar(self):
        with self.assertRaises(ValueError):   # harga minus
            Kamar("104", "AC", -1)
        with self.assertRaises(ValueError):   # nomor kosong
            Kamar("", "AC", 700000)
        with self.assertRaises(ValueError):   # nomor kembar
            self.layanan.tambah(Kamar("101", "AC", 700000))

    def test_cari(self):
        hasil = self.layanan.cari("siti")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].nomor, "103")
        self.assertEqual(len(self.layanan.cari("081234567802")), 1)   # cari no HP
        self.assertEqual(self.layanan.cari("tidak ada"), [])

    def test_urutkan(self):
        naik = self.layanan.urutkan("harga")
        self.assertEqual([k.harga for k in naik], [600000, 800000, 900000])
        turun = self.layanan.urutkan("harga", turun=True)
        self.assertEqual(turun[0].harga, 900000)
        sisa = self.layanan.urutkan("sisa", turun=True)
        self.assertEqual(sisa[0].nomor, "102")   # sisa 900000 paling besar
        with self.assertRaises(ValueError):   # kolom tidak dikenal
            self.layanan.urutkan("warna")

    def test_filter_dan_total(self):
        hasil = self.layanan.filter_kamar(tipe="AC", harga_maks=850000)
        self.assertEqual(hasil[0].nomor, "103")
        terisi = self.layanan.filter_kamar(status="Terisi")
        self.assertEqual(self.layanan.total_harga(*terisi), 1400000)

    def test_ubah_dan_hapus(self):
        self.layanan.ubah("102", penghuni="Rina", harga=950000)
        kamar = self.layanan.cari_nomor("102")
        self.assertEqual(kamar.status, "Terisi")
        self.assertEqual(kamar.harga, 950000)
        self.layanan.hapus("101")
        self.assertIsNone(self.layanan.cari_nomor("101"))

    def test_pembayaran(self):
        budi = self.layanan.cari_nomor("101")
        self.assertEqual(budi.total_bayar, 600000)   # 200000 + 400000
        self.assertEqual(budi.sisa, 0)               # 600000 - 600000
        self.assertEqual(budi.pembayaran, "Lunas")
        siti = self.layanan.cari_nomor("103")
        self.assertEqual(siti.sisa, 500000)          # 800000 - 300000
        self.assertEqual(siti.pembayaran, "Belum Lunas")
        self.assertEqual(self.layanan.cari_nomor("102").pembayaran, "Kosong")

    def test_validasi_pembayaran(self):
        with self.assertRaises(ValueError):   # DP negatif
            Kamar("104", "AC", 900000, "Rina", "081234567803", -1)
        with self.assertRaises(ValueError):   # total bayar melebihi harga
            Kamar("104", "AC", 900000, "Rina", "081234567803", 600000, 400000)
        with self.assertRaises(ValueError):   # nomor HP berisi huruf
            Kamar("104", "AC", 900000, "Rina", "08abc")
        with self.assertRaises(ValueError):   # DP tanpa penghuni
            Kamar("104", "AC", 900000, "", "", 100000)

    def test_kosongkan(self):
        self.layanan.kosongkan("103")
        kamar = self.layanan.cari_nomor("103")
        self.assertEqual(kamar.status, "Kosong")
        self.assertEqual(kamar.dp, 0)
        self.assertEqual(kamar.no_hp, "")


class UjiStorage(unittest.TestCase):
    """Menguji baca/tulis file CSV memakai folder sementara."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "kamar.csv")

    def tearDown(self):
        self.folder.cleanup()

    def test_simpan_dan_muat(self):
        penyimpanan = PenyimpananCSV(self.path)
        penyimpanan.simpan([Kamar("101", "AC", 900000, "Budi", "081234567801", 300000)])
        hasil = penyimpanan.muat()
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].penghuni, "Budi")
        self.assertEqual(hasil[0].no_hp, "081234567801")
        self.assertEqual(hasil[0].dp, 300000)

    def test_file_hilang_dibuat_baru(self):
        hasil = PenyimpananCSV(self.path).muat()   # file belum ada
        self.assertEqual(hasil, [])
        self.assertTrue(os.path.exists(self.path))

    def test_baris_rusak_dilewati(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("nomor,tipe,harga,penghuni\n101,AC,abc,\n102,AC,800000,Siti\n")
        penyimpanan = PenyimpananCSV(self.path)
        self.assertEqual(len(penyimpanan.muat()), 1)
        self.assertEqual(penyimpanan.baris_rusak, 1)


if __name__ == "__main__":
    unittest.main()