from models.equipment import Equipment

class AudioEquipment(Equipment):
    def __init__(self, equipment_id, nama, deskripsi, tipe_perangkat, status="Active"):
        super().__init__(equipment_id, nama, deskripsi, status)
        self.tipe_perangkat = tipe_perangkat

    def get_kategori(self):
        return "Audio"

    def get_detail(self):
        return f"{super().get_detail()}, Tipe perangkat: {self.tipe_perangkat}"


class VisualEquipment(Equipment):
    def __init__(self, equipment_id, nama, deskripsi, ukuran_layar, status="Active"):
        super().__init__(equipment_id, nama, deskripsi, status)
        self.ukuran_layar = ukuran_layar

    def get_kategori(self):
        return "Visual"

    def get_detail(self):
        return f"{super().get_detail()}, Ukuran layar: {self.ukuran_layar}"


class Furniture(Equipment):
    def __init__(self, equipment_id, nama, deskripsi, material, status="Active"):
        super().__init__(equipment_id, nama, deskripsi, status)
        self.material = material

    def get_kategori(self):
        return "Furniture"

    def get_detail(self):
        return f"{super().get_detail()}, Material: {self.material}"