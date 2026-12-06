from models.detail_reservasi import DetailReservasi

class Penyerahan:
    def __init__(
        self, penyerahan_id, reservasi, tanggal_penyerahan,
        list_equipment=None, status=""
    ):
        self.penyerahan_id = penyerahan_id
        self.reservasi = reservasi
        self.tanggal_penyerahan = tanggal_penyerahan
        self.list_equipment = list_equipment if list_equipment is not None else []
        self.status = status

    def ubah_status(self, status_baru):
        self.status = status_baru

    def lihat_equipment(self):
        for detail in self.list_equipment:
            print(f"{detail.equipment.nama} - {detail.quantity}")

    def tambah_equipment(self, equipment, quantity):
        if equipment.status != "Active":
            raise ValueError("Equipment tidak aktif dan tidak bisa diserahkan")
        if quantity <= 0:
            raise ValueError("Quantity harus lebih dari 0")
        for detail in self.list_equipment:
            if detail.equipment == equipment:
                detail.update_quantity(detail.quantity + quantity)
                return detail
        detail = DetailReservasi(equipment, quantity)
        self.list_equipment.append(detail)
        return detail
        