from datetime import datetime

from models.reservasi import Reservasi


class ReservasiService:
    def __init__(self):
        self.reservasi_list = []
        self.next_id = 1

    def buat_reservasi(self, event, tanggal_reservasi=None):
        if tanggal_reservasi is None:
            tanggal_reservasi = datetime.now()
        elif isinstance(tanggal_reservasi, str):
            tanggal_reservasi = datetime.fromisoformat(tanggal_reservasi)

        reservasi = Reservasi(
            reservasi_id=self.next_id,
            event=event,
            tanggal_reservasi=tanggal_reservasi,
            status="Pending",
        )
        self.reservasi_list.append(reservasi)
        self.next_id += 1
        return reservasi

    def get_by_id(self, reservasi_id):
        for r in self.reservasi_list:
            if r.reservasi_id == reservasi_id:
                return r
        return None

    def _is_date_overlap(self, start1, end1, start2, end2):
        # Dua rentang tanggal bentrok jika start1 <= end2 dan start2 <= end1
        return start1 <= end2 and start2 <= end1

    def cek_ketersediaan(self, equipment, start_date, end_date):
        terpakai = 0
        for r in self.reservasi_list:
            if r.status != "Approved":
                continue
            if self._is_date_overlap(start_date, end_date, r.event.start_date, r.event.end_date):
                for item in r.detail_items:
                    if item.equipment.equipment_id == equipment.equipment_id:
                        terpakai += item.jumlah
        return equipment.stok_total - terpakai

    def tambah_equipment_ke_reservasi(self, reservasi_id, equipment, jumlah):
        reservasi = self.get_by_id(reservasi_id)
        if not reservasi:
            raise ValueError(f"Reservasi ID {reservasi_id} tidak ditemukan")
        if reservasi.status != "Pending":
            raise ValueError("Item hanya bisa ditambah saat status reservasi masih Pending")
        return reservasi.tambah_equipment(equipment, jumlah)

    def ubah_jumlah_equipment(self, reservasi_id, equipment_id, new_qty):
        reservasi = self.get_by_id(reservasi_id)
        if not reservasi:
            raise ValueError(f"Reservasi ID {reservasi_id} tidak ditemukan")
        if reservasi.status != "Pending":
            raise ValueError("Jumlah item hanya bisa diubah saat status reservasi masih Pending")
        return reservasi.ubah_jumlah_equipment(equipment_id, new_qty)

    def hapus_equipment_dari_reservasi(self, reservasi_id, equipment_id):
        reservasi = self.get_by_id(reservasi_id)
        if not reservasi:
            raise ValueError(f"Reservasi ID {reservasi_id} tidak ditemukan")
        if reservasi.status != "Pending":
            raise ValueError("Item hanya bisa dihapus saat status reservasi masih Pending")
        return reservasi.hapus_equipment(equipment_id)

    def setujui_reservasi(self, reservasi_id):
        reservasi = self.get_by_id(reservasi_id)
        if not reservasi:
            raise ValueError(f"Reservasi ID {reservasi_id} tidak ditemukan")
        if reservasi.status != "Pending":
            raise ValueError("Hanya reservasi Pending yang dapat disetujui")

        for item in reservasi.detail_items:
            if item.equipment.status in ["Inactive", "Maintenance"]:
                raise ValueError(f"Equipment '{item.equipment.nama}' sedang {item.equipment.status}")

            sisa = self.cek_ketersediaan(item.equipment, reservasi.event.start_date, reservasi.event.end_date)
            if item.jumlah > sisa:
                raise ValueError(
                    f"Stok '{item.equipment.nama}' tidak mencukupi (diminta: {item.jumlah}, tersedia: {sisa})"
                )

        reservasi.ubah_status("Approved")
        return reservasi

    def tolak_reservasi(self, reservasi_id):
        reservasi = self.get_by_id(reservasi_id)
        if not reservasi:
            raise ValueError(f"Reservasi ID {reservasi_id} tidak ditemukan")
        reservasi.ubah_status("Rejected")
        return reservasi

    def batalkan_reservasi(self, reservasi_id):
        reservasi = self.get_by_id(reservasi_id)
        if not reservasi:
            raise ValueError(f"Reservasi ID {reservasi_id} tidak ditemukan")
        reservasi.ubah_status("Cancelled")
        return reservasi

    def get_priority_queue(self):
        pending = [reservasi for reservasi in self.reservasi_list if reservasi.status == "Pending"]
        return sorted(
            pending,
            key=lambda r: (-r.hitung_bobot_kerugian(), r.tanggal_reservasi),
        )
