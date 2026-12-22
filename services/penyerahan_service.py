from datetime import datetime

from models.penyerahan import Penyerahan


class PenyerahanService:
    def __init__(self):
        self.penyerahan_list = []
        self.next_id = 1

    def buat_penyerahan(self, reservasi, penerima, petugas, tanggal_penyerahan=None, catatan=""):
        if reservasi.status != "Approved":
            raise ValueError("Penyerahan hanya dapat dibuat untuk reservasi berstatus Approved")

        if tanggal_penyerahan is None:
            tanggal_penyerahan = datetime.now()
        elif isinstance(tanggal_penyerahan, str):
            tanggal_penyerahan = datetime.fromisoformat(tanggal_penyerahan)

        penyerahan = Penyerahan(
            penyerahan_id=self.next_id,
            reservasi=reservasi,
            tanggal_penyerahan=tanggal_penyerahan,
            penerima=penerima,
            petugas=petugas,
            status="Pending",
            catatan=catatan,
        )
        self.penyerahan_list.append(penyerahan)
        self.next_id += 1
        return penyerahan

    def get_by_id(self, penyerahan_id):
        for p in self.penyerahan_list:
            if p.penyerahan_id == penyerahan_id:
                return p
        return None

    def catat_barang_diserahkan(self, penyerahan_id, equipment, jumlah_diserahkan, kondisi_awal="Baik", catatan=""):
        penyerahan = self.get_by_id(penyerahan_id)
        if not penyerahan:
            raise ValueError(f"Penyerahan ID {penyerahan_id} tidak ditemukan")
        if penyerahan.status != "Pending":
            raise ValueError("Detail barang hanya bisa ditambah saat status penyerahan masih Pending")

        # Pastikan equipment terdaftar di reservasi terkait
        item_reservasi = next(
            (i for i in penyerahan.reservasi.detail_items if i.equipment.equipment_id == equipment.equipment_id),
            None,
        )
        if not item_reservasi:
            raise ValueError(f"Equipment '{equipment.nama}' tidak terdaftar dalam reservasi ini")

        if jumlah_diserahkan > item_reservasi.jumlah:
            raise ValueError(
                f"Jumlah diserahkan ({jumlah_diserahkan}) melebihi jumlah reservasi ({item_reservasi.jumlah})"
            )

        return penyerahan.tambah_detail(equipment, jumlah_diserahkan, kondisi_awal, catatan)

    def konfirmasi_penyerahan(self, penyerahan_id):
        penyerahan = self.get_by_id(penyerahan_id)
        if not penyerahan:
            raise ValueError(f"Penyerahan ID {penyerahan_id} tidak ditemukan")
        if penyerahan.status != "Pending":
            raise ValueError("Hanya penyerahan Pending yang dapat dikonfirmasi")
        if not penyerahan.detail_items:
            raise ValueError("Tidak ada barang yang dicatat untuk diserahkan")

        penyerahan.ubah_status("Handed Over")
        return penyerahan

    def batalkan_penyerahan(self, penyerahan_id):
        penyerahan = self.get_by_id(penyerahan_id)
        if not penyerahan:
            raise ValueError(f"Penyerahan ID {penyerahan_id} tidak ditemukan")
        if penyerahan.status == "Handed Over":
            raise ValueError("Penyerahan yang sudah Handed Over tidak dapat dibatalkan")

        penyerahan.ubah_status("Cancelled")
        return penyerahan

    def list_penyerahan(self, status=None):
        if status:
            return [p for p in self.penyerahan_list if p.status == status]
        return self.penyerahan_list