from models.user import User


class Admin(User):
    def __init__(self, id, username, email, password, no_telp, nim, nama):
        super().__init__(id, username, email, password, no_telp)
        self.nim = nim
        self.nama = nama

    def lihat_profil(self):
        super().lihat_profil()
        print(f"NIM: {self.nim}")
        print(f"Nama: {self.nama}")