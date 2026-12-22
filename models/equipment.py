

class Equipment:
    status_tersedia = ["Active", "Inactive", "Maintenance"]

    def __init__(self, equipment_id, nama, stok_total, status="Active", bobot=1):
        self.equipment_id = equipment_id
        self.nama = nama
        self.stok_total = stok_total
        self.status = status
        self.bobot = bobot

    def get_kategori(self):
        return "Umum"

    def get_detail(self):
        return f"ID: {self.equipment_id}, Nama: {self.nama}, Stok: {self.stok_total}, Status: {self.status}"