class Denda:
    def __init__(self, denda_id, nominal, pengembalian_id, status_denda="Belum terbayar"):
        self.denda_id = denda_id
        self.nominal = nominal
        self.pengembalian_id = pengembalian_id
        self.status_denda = status_denda

    def ubah_status_denda(self, status_baru):
        self.status_denda = status_baru
        return self.status_denda

    def jumlah_nominal(self):
        return self.nominal

class DendaTelat(Denda):
    def __init__(self, denda_id, nominal, pengembalian_id, jumlah_hari, jumlah_unit, status_denda="Belum terbayar"):
        super().__init__(denda_id, nominal, pengembalian_id, status_denda)
        self.jumlah_hari = jumlah_hari
        self.jumlah_unit = jumlah_unit

    def jumlah_nominal(self):
        return self.nominal * self.jumlah_hari * self.jumlah_unit

class DendaHilang(Denda):
    def __init__(self, denda_id, nominal, pengembalian_id, jumlah_unit, status_denda="Belum terbayar"):
        super().__init__(denda_id, nominal, pengembalian_id, status_denda)
        self.jumlah_unit = jumlah_unit

    def jumlah_nominal(self):
        return self.nominal * self.jumlah_unit

class DendaRusak(Denda):
    def __init__(self, denda_id, nominal, pengembalian_id, kerusakan, jumlah_unit, status_denda="Belum terbayar"):
        super().__init__(denda_id, nominal, pengembalian_id, status_denda)
        self.kerusakan = kerusakan
        self.jumlah_unit = jumlah_unit

    def jumlah_nominal(self):
        return self.nominal * self.jumlah_unit