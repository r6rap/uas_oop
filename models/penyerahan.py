class DetailPenyerahan:
    kondisi_valid = ["Baik", "Rusak Ringan", "Rusak Berat"]

    def __init__(self, equipment, jumlah_diserahkan, kondisi_awal="Baik", catatan=""):
        if jumlah_diserahkan <= 0:
            raise ValueError("Jumlah penyerahan harus lebih dari 0")
        if kondisi_awal not in self.kondisi_valid:
            raise ValueError(f"Kondisi awal tidak valid. Pilih dari: {self.kondisi_valid}")

        self.equipment = equipment
        self.jumlah_diserahkan = jumlah_diserahkan
        self.kondisi_awal = kondisi_awal
        self.catatan = catatan


class Penyerahan:
    status_penyerahan = ["Pending", "Handed Over", "Cancelled"]

    def __init__(self, penyerahan_id, reservasi, tanggal_penyerahan, penerima, petugas, status="Pending", catatan=""):
        self.penyerahan_id = penyerahan_id
        self.reservasi = reservasi
        self.tanggal_penyerahan = tanggal_penyerahan
        self.penerima = penerima  # Nama / objek PenanggungJawab
        self.petugas = petugas    # Nama / objek Admin/Petugas Gudang
        self.status = status
        self.catatan = catatan
        self.detail_items = []  # List of DetailPenyerahan

    def tambah_detail(self, equipment, jumlah_diserahkan, kondisi_awal="Baik", catatan=""):
        detail = DetailPenyerahan(equipment, jumlah_diserahkan, kondisi_awal, catatan)
        self.detail_items.append(detail)
        return detail

    def ubah_status(self, new_status):
        if new_status not in self.status_penyerahan:
            raise ValueError(f"Status penyerahan tidak valid. Pilih dari: {self.status_penyerahan}")
        self.status = new_status