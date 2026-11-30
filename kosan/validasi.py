"""Modul validasi: memeriksa input kamar dan pembayaran sebelum disimpan."""

# Tipe kamar yang boleh dipakai
TIPE_VALID = ("Standar", "AC")


def validasi_kamar(nomor, tipe, harga):
    """Periksa nomor, tipe, dan harga kamar.

    Mengembalikan harga dalam bentuk int.
    Melempar ValueError kalau ada input yang tidak sesuai.
    """
    # Nomor kamar wajib diisi
    if not str(nomor).strip():
        raise ValueError("Nomor kamar wajib diisi")

    # Tipe harus salah satu dari TIPE_VALID
    if tipe not in TIPE_VALID:
        raise ValueError("Tipe harus Standar atau AC")

    # Harga harus angka
    try:
        harga = int(harga)
    except (ValueError, TypeError):
        raise ValueError("Harga harus berupa angka")

    # Harga tidak boleh negatif
    if harga < 0:
        raise ValueError("Harga tidak boleh negatif")

    return harga


def ke_angka(nilai, nama):
    """Ubah nilai jadi int. Isian kosong dianggap 0, negatif ditolak."""
    if str(nilai).strip() == "":
        return 0
    try:
        angka = int(nilai)
    except (ValueError, TypeError):
        raise ValueError(nama + " harus berupa angka")
    if angka < 0:
        raise ValueError(nama + " tidak boleh negatif")
    return angka


def validasi_pembayaran(harga, penghuni, no_hp, dp, pelunasan):
    """Periksa nomor HP, DP, dan pelunasan.

    Mengembalikan (no_hp, dp, pelunasan). Melempar ValueError kalau salah.
    """
    dp = ke_angka(dp, "DP")
    pelunasan = ke_angka(pelunasan, "Pelunasan")
    no_hp = str(no_hp).strip()

    # Nomor HP boleh kosong, tapi kalau diisi harus 10-13 angka
    if no_hp and not (no_hp.isdigit() and 10 <= len(no_hp) <= 13):
        raise ValueError("Nomor HP harus 10-13 angka")

    # Kamar tanpa penghuni tidak boleh punya HP / pembayaran
    if not str(penghuni).strip() and (no_hp or dp or pelunasan):
        raise ValueError("Isi nama penghuni dulu")

    # Total bayar tidak boleh lebih dari harga kamar
    if dp + pelunasan > harga:
        raise ValueError("Total pembayaran melebihi harga kamar")

    return no_hp, dp, pelunasan