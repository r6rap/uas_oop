import re
from datetime import datetime


def generate_id(prefix, angka):
    return f"{prefix}-{angka:03d}"

def cetak_garis():
    print("-" * 30)

def cetak_judul(teks):
    cetak_garis()
    print(teks)
    cetak_garis()

def validasi_password(password):
    if len(password) < 8:
        return False
    if not re.search(r"[0-9]", password):
        return False
    return re.search(r"[@#$]", password)
    
def input_password(pesan):
    while True:
        pw = input(pesan)
        if validasi_password(pw):
            return pw
        print("Password harus minimal 8 karakter, mengandung angka, dan simbol unik (@, #, $)")

def validasi_tanggal(teks):
    try:
        return datetime.strptime(teks, "%d-%m-%Y")
    except ValueError:
        return None

def format_tanggal(tanggal):
    return tanggal.strftime("%d-%m-%Y")

def input_angka(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("Masukkan angka yang benar")
