from models.gudang import Gudang


class GudangService:
    def __init__(self, gudang=None):
        self.gudang = gudang if gudang is not None else Gudang(1, "Gudang Utama", "Kampus")

    def tambah_equipment(self, equipment, jumlah=1):
        return self.gudang.tambah_equipment(equipment, jumlah)

    def update_stok(self, equipment, jumlah):
        return self.gudang.update_stok(equipment, jumlah)

    def list_by_kategori(self, kategori):
        return self.gudang.list_by_kategori(kategori)

    def stok_equipment(self, equipment):
        return self.gudang.stok_equipment(equipment)

    def hapus_equipment(self, equipment_id):
        return self.gudang.hapus_equipment(equipment_id)

    def get_by_id(self, equipment_id):
        for eq in self.gudang.daftar_equipment:
            if eq.equipment_id == equipment_id:
                return eq
        return None

    def list_semua_equipment(self):
        return self.gudang.daftar_equipment

    def cari_equipment(self, keyword):
        return self.gudang.cari_equipment(keyword)

    def list_equipment_by_kategori(self, kategori):
        return self.gudang.list_equipment_by_kategori(kategori)

    def tambah_stok(self, equipment_id, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah penambahan stok harus lebih dari 0")
        eq = self.get_by_id(equipment_id)
        if not eq:
            raise ValueError(f"Equipment dengan ID {equipment_id} tidak ditemukan")
        eq.stok_total += jumlah
        return eq

    def kurangi_stok(self, equipment_id, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah pengurangan stok harus lebih dari 0")
        eq = self.get_by_id(equipment_id)
        if not eq:
            raise ValueError(f"Equipment dengan ID {equipment_id} tidak ditemukan")
        if eq.stok_total - jumlah < 0:
            raise ValueError(
                f"Stok '{eq.nama}' tidak boleh negatif (stok saat ini: {eq.stok_total}, dikurangi: {jumlah})"
            )
        eq.stok_total -= jumlah
        return eq

    def ubah_status_equipment(self, equipment_id, new_status):
        valid_status = ["Active", "Inactive", "Maintenance"]
        if new_status not in valid_status:
            raise ValueError(f"Status tidak valid. Pilih dari: {valid_status}")
        eq = self.get_by_id(equipment_id)
        if not eq:
            raise ValueError(f"Equipment dengan ID {equipment_id} tidak ditemukan")
        eq.status = new_status
        return eq
