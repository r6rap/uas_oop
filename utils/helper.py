from datetime import datetime


def cetak_garis():
    print("-" * 30)


def cetak_judul(teks):
    cetak_garis()
    print(teks)
    cetak_garis()


def validasi_tanggal(teks):
    try:
        return datetime.strptime(teks, "%d-%m-%Y")
    except ValueError:
        return None


def format_tanggal(tanggal):
    return tanggal.strftime("%d-%m-%Y")


def generate_id(prefix, angka):
    return f"{prefix}-{angka:03d}"


def input_angka(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("Masukkan angka yang benar")
