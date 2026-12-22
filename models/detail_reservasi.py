class DetailReservasi:
    def __init__(self, equipment, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah equipment harus lebih dari 0")
        self.equipment = equipment
        self.jumlah = jumlah

    def update_qty(self, new_qty):
        if new_qty <= 0:
            raise ValueError("Jumlah equipment harus lebih dari 0")
        self.jumlah = new_qty