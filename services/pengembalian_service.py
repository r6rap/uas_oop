from datetime import datetime
from models.pengembalian import Pengembalian


class PengembalianService:
    def __init__(self):
        self.pengembalian_list = []
        self.next_id = 1

    def buat_pengembalian(self, reservasi, tanggal_kembali=None, catatan=""):
        if reservasi.status != "Approved":
            raise ValueError("Pengembalian hanya dapat dibuat untuk reservasi berstatus Approved")

        if tanggal_kembali is None:
            tanggal_kembali = datetime.now()
        elif isinstance(tanggal_kembali, str):
            tanggal_kembali = datetime.fromisoformat(tanggal_kembali)

        pengembalian = Pengembalian(
            pengembalian_id=self.next_id,
            reservasi=reservasi,
            tanggal_kembali=tanggal_kembali,
            status="Pending",
            catatan=catatan,
        )
        self.pengembalian_list.append(pengembalian)
        self.next_id += 1
        return pengembalian

    def get_by_id(self, pengembalian_id):
        for p in self.pengembalian_list:
            if p.pengembalian_id == pengembalian_id:
                return p
        return None

    def catat_barang_kembali(self, pengembalian_id, equipment, jumlah_kembali, kondisi="Baik", catatan=""):
        pengembalian = self.get_by_id(pengembalian_id)
        if not pengembalian:
            raise ValueError(f"Pengembalian ID {pengembalian_id} tidak ditemukan")
        if pengembalian.status != "Pending":
            raise ValueError("Detail barang hanya bisa ditambah saat status pengembalian masih Pending")

        # Pastikan equipment memang ada di reservasi terkait
        item_reservasi = next(
            (i for i in pengembalian.reservasi.detail_items if i.equipment.equipment_id == equipment.equipment_id),
            None,
        )
        if not item_reservasi:
            raise ValueError(f"Equipment '{equipment.nama}' tidak terdaftar dalam reservasi ini")

        if jumlah_kembali > item_reservasi.jumlah:
            raise ValueError(
                f"Jumlah kembali ({jumlah_kembali}) melebihi jumlah pinjam ({item_reservasi.jumlah})"
            )

        return pengembalian.tambah_detail(equipment, jumlah_kembali, kondisi, catatan)

    def verifikasi_pengembalian(self, pengembalian_id):
        pengembalian = self.get_by_id(pengembalian_id)
        if not pengembalian:
            raise ValueError(f"Pengembalian ID {pengembalian_id} tidak ditemukan")
        if pengembalian.status != "Pending":
            raise ValueError("Hanya pengembalian Pending yang dapat diverifikasi")

        pengembalian.ubah_status("Verified")
        return pengembalian

    def selesaikan_pengembalian(self, pengembalian_id):
        pengembalian = self.get_by_id(pengembalian_id)
        if not pengembalian:
            raise ValueError(f"Pengembalian ID {pengembalian_id} tidak ditemukan")
        if pengembalian.status not in ["Pending", "Verified"]:
            raise ValueError("Pengembalian sudah selesai sebelumnya")

        pengembalian.ubah_status("Completed")
        pengembalian.reservasi.ubah_status("Completed")
        return pengembalian

    def list_pengembalian(self, status=None):
        if status:
            return [p for p in self.pengembalian_list if p.status == status]
        return self.pengembalian_list