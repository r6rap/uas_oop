import unittest

from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment
from models.gudang import Gudang
from services.gudang_service import GudangService


class DummyGudang(Gudang):
    def __init__(self, gudang_id="G1", nama="Gudang A", lokasi="Kampus"):
        super().__init__(gudang_id, nama, lokasi)

class DummyGudangService(GudangService):
    def __init__(self, gudang):
        super().__init__(gudang)
    def muat_equipment(self): pass
    def simpan_equipment(self): pass

class TestGudangService(unittest.TestCase):
    def setUp(self):
        self.gudang = DummyGudang()
        self.service = DummyGudangService(self.gudang)

    def test_tambah_equipment_umum(self):
        eq = Equipment("E1", "Kursi", "Kursi plastik")
        self.service.tambah_equipment(eq, 10)
        self.assertIn(eq, self.gudang.daftar_equipment)
        self.assertEqual(self.gudang.daftar_equipment[eq], 10)

    def test_tambah_equipment_khusus(self):
        audio = AudioEquipment("A1", "Speaker", "Speaker aktif", "Bluetooth")
        self.service.tambah_equipment(audio, 5)
        self.assertIn(audio, self.gudang.daftar_equipment)
        self.assertEqual(self.gudang.daftar_equipment[audio], 5)

    def test_update_stok(self):
        eq = Equipment("E2", "Meja", "Meja lipat")
        self.service.tambah_equipment(eq, 3)
        self.service.update_stok(eq, 2)
        self.assertEqual(self.gudang.daftar_equipment[eq], 5)
        self.service.update_stok(eq, -1)
        self.assertEqual(self.gudang.daftar_equipment[eq], 4)
        with self.assertRaises(ValueError):
            self.service.update_stok(eq, -10)  # stok tidak cukup

    def test_cari_equipment(self):
        eq1 = Equipment("E3", "Proyektor", "Proyektor LCD")
        eq2 = Equipment("E4", "Kabel HDMI", "Kabel panjang")
        self.service.tambah_equipment(eq1, 2)
        self.service.tambah_equipment(eq2, 5)
        hasil = self.service.cari_equipment("proyektor")
        self.assertIn(eq1, hasil)
        self.assertNotIn(eq2, hasil)

    def test_list_by_kategori(self):
        audio = AudioEquipment("A2", "Mic", "Mic wireless", "Wireless")
        visual = VisualEquipment("V1", "Monitor", "Monitor LED", "24 inch")
        furniture = Furniture("F1", "Lemari", "Lemari kayu", "Kayu")
        self.service.tambah_equipment(audio, 1)
        self.service.tambah_equipment(visual, 1)
        self.service.tambah_equipment(furniture, 1)
        hasil_audio = self.service.list_by_kategori("Audio")
        hasil_visual = self.service.list_by_kategori("Visual")
        hasil_furniture = self.service.list_by_kategori("Furniture")
        self.assertIn(audio, hasil_audio)
        self.assertIn(visual, hasil_visual)
        self.assertIn(furniture, hasil_furniture)

    def test_hapus_equipment(self):
        eq = Equipment("E5", "Whiteboard", "Papan tulis")
        self.service.tambah_equipment(eq, 2)
        self.gudang.hapus_equipment(eq)
        self.assertNotIn(eq, self.gudang.daftar_equipment)

    def test_stok_equipment(self):
        eq = Equipment("E6", "Laptop", "Laptop Lenovo")
        self.service.tambah_equipment(eq, 7)
        stok = self.service.stok_equipment(eq)
        self.assertEqual(stok, 7)
        eq_fake = Equipment("E999", "Fake", "Tidak ada")
        with self.assertRaises(ValueError):
            self.service.stok_equipment(eq_fake)

if __name__ == "__main__":
    unittest.main()
