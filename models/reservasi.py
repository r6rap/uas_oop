from models.detail_reservasi import DetailReservasi


class Reservasi:
    status_reservasi = ["Pending", "Approved", "Rejected", "Cancelled", "Completed"]

    def __init__(self, reservasi_id, event, tanggal_reservasi, status="Pending"):
        self.reservasi_id = reservasi_id
        self.event = event
        self.tanggal_reservasi = tanggal_reservasi
        self.status = status
        self.detail_items = []

    def ubah_status(self, new_status):
        if new_status not in self.status_reservasi:
            raise ValueError("status reservasi tidak valid")
        self.status = new_status

    def tambah_equipment(self, equipment, jumlah):
        if equipment.status in ["Inactive", "Maintenance"]:
            raise ValueError(
                f"equipment '{equipment.nama}' berstatus {equipment.status} dan tidak bisa direservasi"
            )
        if jumlah <= 0:
            raise ValueError("jumlah equipment harus lebih dari 0")

        for item in self.detail_items:
            if item.equipment.equipment_id == equipment.equipment_id:
                item.update_qty(item.jumlah + jumlah)
                return item

        detail = DetailReservasi(equipment, jumlah)
        self.detail_items.append(detail)
        return detail

    def ubah_jumlah_equipment(self, equipment_id, new_qty):
        for item in self.detail_items:
            if item.equipment.equipment_id == equipment_id:
                item.update_qty(new_qty)
                return item
        raise ValueError("equipment tidak ditemukan dalam reservasi ini")

    def hapus_equipment(self, equipment_id):
        for item in self.detail_items:
            if item.equipment.equipment_id == equipment_id:
                self.detail_items.remove(item)
                return True
        raise ValueError("equipment tidak ditemukan dalam reservasi ini")

    def hitung_bobot_kerugian(self):
        total_kerugian = sum(item.jumlah * item.equipment.bobot for item in self.detail_items)
        return self.event.bobot_prioritas + total_kerugian