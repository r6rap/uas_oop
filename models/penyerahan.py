from datetime import datetime
from models.detail_reservasi import DetailReservasi
from models.priority_queue import PRIORITAS_TINGKAT, validasi_prioritas

class Penyerahan:
    def __init__(
        self, penyerahan_id, reservasi, tanggal_penyerahan,
        list_equipment=None, status="", prioritas=None
    ):
        self.penyerahan_id = penyerahan_id
        self.reservasi = reservasi
        self.tanggal_penyerahan = tanggal_penyerahan
        self.list_equipment = list_equipment if list_equipment is not None else []
        self.status = status
        if prioritas is None:
            prioritas_default = (
                reservasi.prioritas
                if reservasi is not None and hasattr(reservasi, "prioritas")
                else "Sedang"
            )
            self.prioritas = validasi_prioritas(prioritas_default)
        else:
            self.prioritas = validasi_prioritas(prioritas)

    def ubah_status(self, status_baru):
        self.status = status_baru

    def ubah_prioritas(self, prioritas_baru):
        self.prioritas = validasi_prioritas(prioritas_baru)

    def get_kunci_prioritas(self):
        """Kunci prioritas penyerahan: tingkat prioritas, event terdekat, lalu tanggal penyerahan."""
        bobot = PRIORITAS_TINGKAT[self.prioritas]
        tanggal_event = (
            self.reservasi.event.start_date
            if self.reservasi is not None and self.reservasi.event is not None
            else datetime.max
        )
        return (bobot, tanggal_event, self.tanggal_penyerahan)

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
        