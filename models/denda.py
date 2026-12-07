class Denda:
    status = ["terbayar", "belum terbayar"]
    def __init__(self, denda_id, nominal, pengembalian_id, status_denda="belum terbayar"):
        self.denda_id = denda_id
        self.nominal = nominal
        self.pengembalian_id = pengembalian_id
        self.status_denda = status_denda