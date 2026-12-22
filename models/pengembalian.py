class DetailPengembalian:
    kondisi_valid = ["Baik", "Rusak", "Hilang"]

    def __init__(self, equipment, jumlah_kembali, kondisi="Baik", catatan=""):
        if jumlah_kembali < 0:
            raise ValueError("Jumlah pengembalian tidak boleh negatif")
        if kondisi not in self.kondisi_valid:
            raise ValueError(f"Kondisi tidak valid. Pilih dari: {self.kondisi_valid}")

        self.equipment = equipment
        self.jumlah_kembali = jumlah_kembali
        self.kondisi = kondisi
        self.catatan = catatan


class Pengembalian:
    status_pengembalian = ["Pending", "Verified", "Completed"]

    def __init__(self, pengembalian_id, reservasi, tanggal_kembali, status="Pending", catatan=""):
        self.pengembalian_id = pengembalian_id
        self.reservasi = reservasi
        self.tanggal_kembali = tanggal_kembali
        self.status = status
        self.catatan = catatan
        self.detail_items = []  # List of DetailPengembalian

    def tambah_detail(self, equipment, jumlah_kembali, kondisi="Baik", catatan=""):
        detail = DetailPengembalian(equipment, jumlah_kembali, kondisi, catatan)
        self.detail_items.append(detail)
        return detail

    def ubah_status(self, new_status):
        if new_status not in self.status_pengembalian:
            raise ValueError(f"Status pengembalian tidak valid. Pilih dari: {self.status_pengembalian}")
        self.status = new_status

    def is_terlambat(self):
        return self.tanggal_kembali > self.reservasi.event.end_date

    def hitung_hari_terlambat(self):
        if not self.is_terlambat():
            return 0
        selisih = self.tanggal_kembali.date() - self.reservasi.event.end_date.date()
        return selisih.days

    def ada_kerusakan_atau_hilang(self):
        return any(item.kondisi in ["Rusak", "Hilang"] for item in self.detail_items)