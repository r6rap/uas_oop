from models.user import User


class PenanggungJawab(User):
    def __init__(self, id, username, email, password, no_telp, nim, nama, prodi, fakultas):
        super().__init__(id, username, email, password, no_telp)
        self.nim = nim
        self.nama = nama
        self.prodi = prodi
        self.fakultas = fakultas

    def lihat_profil(self):
        super().lihat_profil()
        print(f"NIM: {self.nim}")
        print(f"Nama: {self.nama}")
        print(f"Prodi: {self.prodi}")
        print(f"Fakultas: {self.fakultas}")
