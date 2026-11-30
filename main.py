"""Titik masuk GUI aplikasi Data Kosan."""

import os
import tkinter as tk

from kosan.services import KosService
from kosan.storage import PenyimpananCSV
from kosan.ui import AplikasiKosan


def main():
    """Muat data dari CSV, lalu buka jendela aplikasi."""
    folder = os.path.dirname(os.path.abspath(__file__))
    penyimpanan = PenyimpananCSV(os.path.join(folder, "data", "kamar.csv"))
    service = KosService(penyimpanan.muat())

    root = tk.Tk()
    AplikasiKosan(root, service, penyimpanan)
    root.mainloop()


if __name__ == "__main__":
    main()
