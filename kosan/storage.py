"""Modul storage: membaca dan menyimpan data kamar ke file CSV."""

import csv

from kosan.services import Kamar

JUDUL = ["nomor", "tipe", "harga", "penghuni", "no_hp", "dp", "pelunasan"]


class PenyimpananCSV:
    """Menyimpan daftar kamar ke file CSV supaya data tidak hilang."""

    def __init__(self, nama_file):
        self.nama_file = nama_file
        self.baris_rusak = 0  # jumlah baris yang dilewati saat membaca

    def muat(self):
        """Baca file CSV jadi daftar Kamar.

        - File belum ada  -> dibuat baru (mode 'x'), daftar kosong.
        - Baris rusak     -> dilewati, jumlahnya dicatat di baris_rusak.
        """
        daftar = []
        self.baris_rusak = 0
        try:
            with open(self.nama_file, "r", newline="", encoding="utf-8") as file:
                pembaca = csv.reader(file)
                next(pembaca, None)  # lewati judul kolom
                for baris in pembaca:
                    if not baris:  # baris kosong dilewati
                        continue
                    try:
                        daftar.append(Kamar(*baris[:7]))
                    except (ValueError, TypeError):
                        self.baris_rusak += 1
        except FileNotFoundError:
            with open(self.nama_file, "x", newline="", encoding="utf-8") as file:
                csv.writer(file).writerow(JUDUL)
        return daftar

    def simpan(self, daftar):
        """Tulis seluruh daftar kamar ke file CSV (mode 'w')."""
        with open(self.nama_file, "w", newline="", encoding="utf-8") as file:
            penulis = csv.writer(file)
            penulis.writerow(JUDUL)
            for k in daftar:
                penulis.writerow([k.nomor, k.tipe, k.harga, k.penghuni,
                                  k.no_hp, k.dp, k.pelunasan])