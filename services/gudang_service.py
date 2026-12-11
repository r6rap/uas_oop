import csv
import os
from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment
from models.gudang import Gudang


class GudangService:
    def __init__(self, gudang, file_path="equipment.csv"):
        if not isinstance(gudang, Gudang):
            raise ValueError("Data gudang tidak valid")
        self.gudang = gudang
        self.file_path = file_path
        self._stok_listeners = []
        self.muat_equipment()

    def tambah_stok_listener(self, callback):
        """Mendaftarkan callback yang dipanggil saat stok equipment bertambah."""
        if callback not in self._stok_listeners:
            self._stok_listeners.append(callback)

    def _beritahu_stok_bertambah(self, equipment, jumlah):
        if jumlah > 0:
            for listener in self._stok_listeners:
                listener(equipment, jumlah)

    def muat_equipment(self):
        if not os.path.exists(self.file_path):
            return
        self.gudang.daftar_equipment = {}
        with open(self.file_path, "r", newline="", encoding="utf-8") as file:
            pembaca = csv.DictReader(file)
            for data in pembaca:
                kategori = data["kategori"]
                if kategori == "Audio":
                    equipment = AudioEquipment(
                        data["equipment_id"], data["nama"], data["deskripsi"],
                        data["nilai_khusus"], data["status"]
                    )
                elif kategori == "Visual":
                    equipment = VisualEquipment(
                        data["equipment_id"], data["nama"], data["deskripsi"],
                        data["nilai_khusus"], data["status"]
                    )
                elif kategori == "Furniture":
                    equipment = Furniture(
                        data["equipment_id"], data["nama"], data["deskripsi"],
                        data["nilai_khusus"], data["status"]
                    )
                elif kategori == "Umum":
                    equipment = Equipment(
                        data["equipment_id"], data["nama"], data["deskripsi"],
                        data["status"]
                    )
                else:
                    raise ValueError("Kategori equipment di CSV tidak valid")
                self.gudang.tambah_equipment(equipment, int(data["stok"]))

    def simpan_equipment(self):
        kolom = [
            "equipment_id", "nama", "deskripsi", "status", "kategori",
            "nilai_khusus", "stok"
        ]
        with open(self.file_path, "w", newline="", encoding="utf-8") as file:
            penulis = csv.DictWriter(file, fieldnames=kolom)
            penulis.writeheader()
            for equipment, stok in self.gudang.daftar_equipment.items():
                nilai_khusus = ""
                if equipment.get_kategori() == "Audio":
                    nilai_khusus = equipment.tipe_perangkat
                elif equipment.get_kategori() == "Visual":
                    nilai_khusus = equipment.ukuran_layar
                elif equipment.get_kategori() == "Furniture":
                    nilai_khusus = equipment.material
                penulis.writerow({
                    "equipment_id": equipment.equipment_id,
                    "nama": equipment.nama,
                    "deskripsi": equipment.deskripsi,
                    "status": equipment.status,
                    "kategori": equipment.get_kategori(),
                    "nilai_khusus": nilai_khusus,
                    "stok": stok
                })

    def tambah_equipment(self, equipment, stok):
        self.gudang.tambah_equipment(equipment, stok)
        self.simpan_equipment()
        self._beritahu_stok_bertambah(equipment, stok)

    def cari_equipment(self, kata_kunci):
        return self.gudang.cari_equipment(kata_kunci)

    def cari_equipment_id(self, equipment_id):
        for equipment in self.gudang.daftar_equipment:
            if equipment.equipment_id == equipment_id:
                return equipment
        return None

    def stok_equipment(self, equipment):
        if equipment not in self.gudang.daftar_equipment:
            raise ValueError("Equipment tidak ditemukan di gudang")
        return self.gudang.daftar_equipment[equipment]

    def update_stok(self, equipment, jumlah):
        self.gudang.update_stok(equipment, jumlah)
        self.simpan_equipment()
        self._beritahu_stok_bertambah(equipment, jumlah)

    def list_by_kategori(self, kategori):
        return self.gudang.list_equipment_by_kategori(kategori)

    def list_equipment(self, tampilkan=True):
        if tampilkan:
            self.gudang.list_equipment()
        hasil = []
        for equipment in self.gudang.daftar_equipment:
            hasil.append(equipment)
        return hasil
