class Gudang:
    def __init__(self, gudang_id, lokasi):
        self.gudang_id = gudang_id
        self.lokasi = lokasi
        self.daftar_equipment = {}

    def tambah_equipment(self, equipment, stok):
        if stok < 0:
            raise ValueError("Stok tidak boleh kurang dari 0")
        if equipment in self.daftar_equipment:
            self.daftar_equipment[equipment] += stok
        else:
            self.daftar_equipment[equipment] = stok

    def hapus_equipment(self, equipment):
        if equipment not in self.daftar_equipment:
            raise ValueError("Equipment tidak ditemukan di gudang")
        del self.daftar_equipment[equipment]

    def list_equipment(self):
        for equipment, stok in self.daftar_equipment.items():
            print(f"{equipment.nama} - stok {stok}")

    def cari_equipment(self, kata_kunci):
        hasil = []
        for equipment in self.daftar_equipment:
            if kata_kunci.lower() in equipment.nama.lower():
                hasil.append(equipment)
        return hasil

    def list_equipment_by_kategori(self, kategori):
        hasil = []
        for equipment in self.daftar_equipment:
            if equipment.get_kategori() == kategori:
                hasil.append(equipment)
        return hasil

    def update_stok(self, equipment, jumlah):
        if equipment not in self.daftar_equipment:
            raise ValueError("Equipment tidak ditemukan di gudang")
        stok_baru = self.daftar_equipment[equipment] + jumlah
        if stok_baru < 0:
            raise ValueError("Stok tidak cukup")
        self.daftar_equipment[equipment] = stok_baru