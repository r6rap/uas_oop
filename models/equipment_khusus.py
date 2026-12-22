from models.equipment import Equipment


class AudioEquipment(Equipment):
    def __init__(self, equipment_id, nama, stok_total, tipe_perangkat, status="Active", bobot=4):
        super().__init__(equipment_id, nama, stok_total, status, bobot)
        self.tipe_perangkat = tipe_perangkat
        self.kategori = "Audio"

    def get_kategori(self):
        return "Audio"

    def get_detail(self):
        return f"{super().get_detail()}, Tipe perangkat: {self.tipe_perangkat}"


class VisualEquipment(Equipment):
    def __init__(self, equipment_id, nama, stok_total, ukuran_layar, status="Active", bobot=6):
        super().__init__(equipment_id, nama, stok_total, status, bobot)
        self.ukuran_layar = ukuran_layar
        self.kategori = "Visual"

    def get_kategori(self):
        return "Visual"

    def get_detail(self):
        return f"{super().get_detail()}, Ukuran layar: {self.ukuran_layar}"


class Furniture(Equipment):
    def __init__(self, equipment_id, nama, stok_total, material, status="Active", bobot=2):
        super().__init__(equipment_id, nama, stok_total, status, bobot)
        self.material = material
        self.kategori = "Furniture"

    def get_kategori(self):
        return "Furniture"

    def get_detail(self):
        return f"{super().get_detail()}, Material: {self.material}"