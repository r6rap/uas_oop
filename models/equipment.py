

class Equipment:
    status_tersedia = ["Active", "Inactive", "Maintenance"]

    def __init__(self, equipment_id, nama, deskripsi, status="Active"):
        self.equipment_id = equipment_id
        self.nama = nama
        self.deskripsi = deskripsi
        self.status = status

    def get_kategori(self):
        return "Umum"

    def get_detail(self):
        return f"ID: {self.equipment_id}, Nama: {self.nama}, Deskripsi: {self.deskripsi}, Status: {self.status}"