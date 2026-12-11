from datetime import datetime
from models.detail_reservasi import DetailReservasi
from models.priority_queue import PRIORITAS_TINGKAT, validasi_prioritas

class Reservasi:
    status_tersedia = [
        "Pending", "Approved", "Waitlisted", "Rejected", "Cancelled", "Completed"
    ]

    def __init__(
        self, reservasi_id, event, tanggal_reservasi, status="Pending",
        prioritas="Sedang"
    ):
        self.reservasi_id = reservasi_id
        self.event = event
        self.tanggal_reservasi = tanggal_reservasi
        self.status = status
        self.prioritas = validasi_prioritas(prioritas)
        self.daftar_detail = []

    def tambah_equipment(self, equipment, quantity):
        if equipment.status != "Active":
            raise ValueError("Equipment tidak aktif dan tidak bisa direservasi")
        if quantity <= 0:
            raise ValueError("Quantity harus lebih dari 0")
        for detail in self.daftar_detail:
            if detail.equipment == equipment:
                detail.update_quantity(detail.quantity + quantity)
                return detail
        detail = DetailReservasi(equipment, quantity)
        self.daftar_detail.append(detail)
        return detail

    def hapus_equipment(self, equipment):
        for detail in self.daftar_detail:
            if detail.equipment == equipment:
                self.daftar_detail.remove(detail)
                return
        raise ValueError("Equipment tidak ditemukan di reservasi")

    def update_equipment(self, equipment, quantity_baru):
        for detail in self.daftar_detail:
            if detail.equipment == equipment:
                detail.update_quantity(quantity_baru)
                return
        raise ValueError("Equipment tidak ditemukan di reservasi")

    def ubah_status(self, status_baru):
        self.status = status_baru

    def ubah_prioritas(self, prioritas_baru):
        self.prioritas = validasi_prioritas(prioritas_baru)

    def get_kunci_prioritas(self):
        """Mengembalikan kunci prioritas: tingkat prioritas, event terdekat, lalu waktu reservasi."""
        bobot = PRIORITAS_TINGKAT[self.prioritas]
        tanggal_event = self.event.start_date if self.event is not None else datetime.max
        return (bobot, tanggal_event, self.tanggal_reservasi)

    def list_event(self):
        self.event.lihat_event()

    def list_equipment(self):
        for detail in self.daftar_detail:
            print(f"{detail.equipment.nama} - {detail.quantity}")