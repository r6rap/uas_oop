class Denda:
    status_denda = ["Belum Lunas", "Lunas", "Dibatalkan"]

    def __init__(self, denda_id, pengembalian, status="Belum Lunas", catatan=""):
        self.denda_id = denda_id
        self.pengembalian = pengembalian
        self.status = status
        self.catatan = catatan
        self.nominal = 0

    def hitung_denda(self):
        raise NotImplementedError("Method hitung_denda() harus di-override oleh kelas turunan")

    def ubah_status(self, new_status):
        if new_status not in self.status_denda:
            raise ValueError(f"Status denda tidak valid. Pilih dari: {self.status_denda}")
        self.status = new_status

    def get_jenis_denda(self):
        return "Umum"


class DendaKeterlambatan(Denda):
    def __init__(self, denda_id, pengembalian, tarif_per_hari=50000, status="Belum Lunas", catatan=""):
        super().__init__(denda_id, pengembalian, status, catatan)
        if tarif_per_hari < 0:
            raise ValueError("Tarif per hari tidak boleh negatif")
        self.tarif_per_hari = tarif_per_hari
        self.hari_terlambat = pengembalian.hitung_hari_terlambat()
        self.nominal = self.hitung_denda()

    def hitung_denda(self):
        return self.hari_terlambat * self.tarif_per_hari

    def get_jenis_denda(self):
        return "Keterlambatan"


class DendaKerusakan(Denda):
    def __init__(self, denda_id, pengembalian, equipment, jumlah_rusak, biaya_perbaikan, status="Belum Lunas", catatan=""):
        super().__init__(denda_id, pengembalian, status, catatan)
        if jumlah_rusak <= 0:
            raise ValueError("Jumlah barang rusak harus lebih dari 0")
        if biaya_perbaikan < 0:
            raise ValueError("Biaya perbaikan tidak boleh negatif")

        self.equipment = equipment
        self.jumlah_rusak = jumlah_rusak
        self.biaya_perbaikan = biaya_perbaikan
        self.nominal = self.hitung_denda()

    def hitung_denda(self):
        return self.jumlah_rusak * self.biaya_perbaikan

    def get_jenis_denda(self):
        return "Kerusakan"


class DendaKehilangan(Denda):
    def __init__(self, denda_id, pengembalian, equipment, jumlah_hilang, harga_ganti, status="Belum Lunas", catatan=""):
        super().__init__(denda_id, pengembalian, status, catatan)
        if jumlah_hilang <= 0:
            raise ValueError("Jumlah barang hilang harus lebih dari 0")
        if harga_ganti < 0:
            raise ValueError("Harga penggantian tidak boleh negatif")

        self.equipment = equipment
        self.jumlah_hilang = jumlah_hilang
        self.harga_ganti = harga_ganti
        self.nominal = self.hitung_denda()

    def hitung_denda(self):
        return self.jumlah_hilang * self.harga_ganti

    def get_jenis_denda(self):
        return "Kehilangan"