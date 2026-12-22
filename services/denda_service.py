from models.denda import DendaKeterlambatan, DendaKerusakan, DendaKehilangan


class DendaService:
    def __init__(self):
        self.denda_list = []
        self.next_id = 1

    def buat_denda_keterlambatan(self, pengembalian, tarif_per_hari=50000, catatan=""):
        if not pengembalian.is_terlambat():
            raise ValueError("Pengembalian ini tidak terlambat")

        denda = DendaKeterlambatan(
            denda_id=self.next_id,
            pengembalian=pengembalian,
            tarif_per_hari=tarif_per_hari,
            catatan=catatan,
        )
        self.denda_list.append(denda)
        self.next_id += 1
        return denda

    def buat_denda_kerusakan(self, pengembalian, equipment, jumlah_rusak, biaya_perbaikan, catatan=""):
        denda = DendaKerusakan(
            denda_id=self.next_id,
            pengembalian=pengembalian,
            equipment=equipment,
            jumlah_rusak=jumlah_rusak,
            biaya_perbaikan=biaya_perbaikan,
            catatan=catatan,
        )
        self.denda_list.append(denda)
        self.next_id += 1
        return denda

    def buat_denda_kehilangan(self, pengembalian, equipment, jumlah_hilang, harga_ganti, catatan=""):
        denda = DendaKehilangan(
            denda_id=self.next_id,
            pengembalian=pengembalian,
            equipment=equipment,
            jumlah_hilang=jumlah_hilang,
            harga_ganti=harga_ganti,
            catatan=catatan,
        )
        self.denda_list.append(denda)
        self.next_id += 1
        return denda

    def get_by_id(self, denda_id):
        for d in self.denda_list:
            if d.denda_id == denda_id:
                return d
        return None

    def lunasi_denda(self, denda_id):
        denda = self.get_by_id(denda_id)
        if not denda:
            raise ValueError(f"Denda ID {denda_id} tidak ditemukan")
        if denda.status == "Dibatalkan":
            raise ValueError("Denda yang sudah dibatalkan tidak dapat dilunasi")

        denda.ubah_status("Lunas")
        return denda

    def batalkan_denda(self, denda_id):
        denda = self.get_by_id(denda_id)
        if not denda:
            raise ValueError(f"Denda ID {denda_id} tidak ditemukan")
        if denda.status == "Lunas":
            raise ValueError("Denda yang sudah lunas tidak dapat dibatalkan")

        denda.ubah_status("Dibatalkan")
        return denda

    def hitung_total_denda_belum_lunas(self, pengembalian_id=None):
        target = self.denda_list
        if pengembalian_id is not None:
            target = [d for d in target if d.pengembalian.pengembalian_id == pengembalian_id]
        return sum(d.hitung_denda() for d in target if d.status == "Belum Lunas")

    def list_denda(self, status=None, jenis=None):
        hasil = self.denda_list
        if status:
            hasil = [d for d in hasil if d.status == status]
        if jenis:
            hasil = [d for d in hasil if d.get_jenis_denda().lower() == jenis.lower()]
        return hasil