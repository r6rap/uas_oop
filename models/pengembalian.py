from models.detail_reservasi import DetailReservasi

class Pengembalian:
    def __init__(self, pengembalian_id, reservasi, tanggal_pengembalian, list_equipment=None, status=""):
        self.pengembalian_id = pengembalian_id
        self.reservasi = reservasi
        self.tanggal_pengembalian = tanggal_pengembalian
        self.status = status

    def check_kondisi_equipment(self):
        for detail in self.reservasi.daftar_detail:
            print(f"{detail.equipment.nama} - {detail.quantity} - {detail.equipment.status}")

    def ubah_status(self, status_baru):
        self.status = status_baru