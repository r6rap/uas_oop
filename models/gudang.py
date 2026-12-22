class Gudang:
    def __init__(self, gudang_id, nama, lokasi):
        self.gudang_id = gudang_id
        self.nama = nama
        self.lokasi = lokasi
        self.daftar_equipment = {}  # Dict[Equipment, jumlah]

    def tambah_equipment(self, equipment, jumlah=1):
        if equipment in self.daftar_equipment:
            self.daftar_equipment[equipment] += jumlah
        else:
            self.daftar_equipment[equipment] = jumlah
        return equipment

    def hapus_equipment(self, equipment_or_id):
        # Bisa menerima objek equipment atau equipment_id
        for eq in list(self.daftar_equipment.keys()):
            if eq == equipment_or_id or eq.equipment_id == equipment_or_id:
                del self.daftar_equipment[eq]
                return True
        raise ValueError(f"Equipment dengan ID {equipment_or_id} tidak ditemukan di gudang")

    def update_stok(self, equipment, jumlah):
        if equipment not in self.daftar_equipment:
            raise ValueError("Equipment tidak ditemukan di gudang")
        if self.daftar_equipment[equipment] + jumlah < 0:
            raise ValueError("Stok tidak cukup")
        self.daftar_equipment[equipment] += jumlah

    def cari_equipment(self, keyword):
        hasil = []
        for eq in self.daftar_equipment:
            if keyword.lower() in eq.nama.lower():
                hasil.append(eq)
        return hasil

    def list_by_kategori(self, kategori):
        hasil = []
        for eq in self.daftar_equipment:
            if hasattr(eq, 'kategori') and eq.kategori == kategori:
                hasil.append(eq)
        return hasil

    def stok_equipment(self, equipment):
        if equipment not in self.daftar_equipment:
            raise ValueError("Equipment tidak ditemukan di gudang")
        return self.daftar_equipment[equipment]

