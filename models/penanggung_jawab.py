class PenanggungJawab:
    def __init__(self, nim, nama, prodi, fakultas):
        self.nim = nim
        self.nama = nama
        self.prodi = prodi
        self.fakultas = fakultas

    def lihat_profil(self):
        print(f"NIM: {self.nim}")
        print(f"Nama: {self.nama}")
        print(f"Prodi: {self.prodi}")
        print(f"Fakultas: {self.fakultas}")
