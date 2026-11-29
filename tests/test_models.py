import unittest
from datetime import datetime
from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment
from models.event import Event
from models.gudang import Gudang
from models.penanggung_jawab import PenanggungJawab
from models.reservasi import Reservasi


class TestPenanggungJawab(unittest.TestCase):
    def setUp(self):
        self.data = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")

    def test_profil(self):
        self.assertEqual(self.data.nim, "123")
        self.assertEqual(self.data.nama, "Ayu")

    def test_atribut_prodi_dan_fakultas(self):
        self.assertEqual(self.data.prodi, "Informatika")
        self.assertEqual(self.data.fakultas, "Teknik")

    def test_lihat_profil(self):
        self.data.lihat_profil()


class TestEvent(unittest.TestCase):
    def setUp(self):
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.mulai = datetime(2026, 12, 1)
        self.selesai = datetime(2026, 12, 2)
        self.event = Event("EVT-001", "Seminar", "Acara kampus", "Informatika",
                           "Aula", self.mulai, self.selesai, self.pj)

    def test_buat_dan_update_event(self):
        self.assertEqual(self.event.status, "Draft")
        self.event.update_event(nama="Seminar OOP")
        self.assertEqual(self.event.nama, "Seminar OOP")
        self.assertEqual(self.event.lokasi, "Aula")

    def test_status_event_lain_disimpan_sebagai_string(self):
        self.event.ubah_status("Scheduled")
        self.assertEqual(self.event.status, "Scheduled")
        self.assertIn("Ongoing", Event.status_tersedia)

    def test_tanggal_selesai_sebelum_mulai(self):
        with self.assertRaises(ValueError):
            Event("EVT-002", "Tes", "", "Informatika", "Aula",
                  self.selesai, self.mulai, self.pj)

    def test_reschedule_event_completed_ditolak(self):
        self.event.ubah_status("Completed")
        with self.assertRaises(ValueError):
            self.event.reschedule(self.mulai, self.selesai)


class TestEquipment(unittest.TestCase):
    def setUp(self):
        self.equipment = Equipment("EQP-001", "Kabel", "Kabel umum")

    def test_kategori_umum(self):
        self.assertEqual(self.equipment.get_kategori(), "Umum")

    def test_status_default(self):
        self.assertEqual(self.equipment.status, "Active")

    def test_status_equipment_lain_disimpan_sebagai_string(self):
        self.equipment.status = "Inactive"
        self.assertEqual(self.equipment.status, "Inactive")
        self.assertIn("Maintenance", Equipment.status_tersedia)

    def test_detail_memuat_nama(self):
        self.assertIn("Kabel", self.equipment.get_detail())


class TestEquipmentKhusus(unittest.TestCase):
    def setUp(self):
        self.audio = AudioEquipment("A-1", "Speaker", "Speaker besar", "Aktif")
        self.visual = VisualEquipment("V-1", "Proyektor", "LCD", "80 inci")
        self.furniture = Furniture("F-1", "Kursi", "Kursi lipat", "Besi")

    def test_polymorphism_kategori(self):
        self.assertEqual(self.audio.get_kategori(), "Audio")
        self.assertEqual(self.visual.get_kategori(), "Visual")
        self.assertEqual(self.furniture.get_kategori(), "Furniture")

    def test_detail_audio(self):
        self.assertIn("Aktif", self.audio.get_detail())

    def test_detail_visual_dan_furniture(self):
        self.assertIn("80 inci", self.visual.get_detail())
        self.assertIn("Besi", self.furniture.get_detail())


class TestGudang(unittest.TestCase):
    def setUp(self):
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.audio = AudioEquipment("A-1", "Speaker", "Speaker", "Wireless")
        self.gudang.tambah_equipment(self.audio, 3)

    def test_cari_dan_kategori(self):
        self.assertEqual(self.gudang.cari_equipment("SPEA"), [self.audio])
        self.assertEqual(self.gudang.list_equipment_by_kategori("Audio"),
                         [self.audio])

    def test_update_stok_sampai_nol(self):
        self.gudang.update_stok(self.audio, -3)
        self.assertEqual(self.gudang.daftar_equipment[self.audio], 0)

    def test_stok_kurang_dan_equipment_tidak_ada(self):
        with self.assertRaises(ValueError):
            self.gudang.update_stok(self.audio, -4)
        with self.assertRaises(ValueError):
            self.gudang.update_stok(Equipment("E-2", "Meja", ""), 1)


class TestReservasi(unittest.TestCase):
    def setUp(self):
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event = Event("EVT-001", "Seminar", "", "Informatika", "Aula",
                           datetime(2026, 12, 1), datetime(2026, 12, 2), self.pj)
        self.equipment = Equipment("EQP-001", "Kabel", "Kabel")
        self.reservasi = Reservasi("RSV-001", self.event, datetime.now())

    def test_tambah_equipment_dan_quantity_digabung(self):
        self.reservasi.tambah_equipment(self.equipment, 2)
        self.reservasi.tambah_equipment(self.equipment, 3)
        self.assertEqual(len(self.reservasi.daftar_detail), 1)
        self.assertEqual(self.reservasi.daftar_detail[0].quantity, 5)

    def test_quantity_nol_ditolak(self):
        with self.assertRaises(ValueError):
            self.reservasi.tambah_equipment(self.equipment, 0)

    def test_status_reservasi_lain_disimpan_sebagai_string(self):
        self.reservasi.ubah_status("Rejected")
        self.assertEqual(self.reservasi.status, "Rejected")
        self.assertIn("Completed", Reservasi.status_tersedia)

    def test_equipment_maintenance_ditolak(self):
        self.equipment.status = "Maintenance"
        with self.assertRaises(ValueError):
            self.reservasi.tambah_equipment(self.equipment, 1)


class TestDetailReservasi(unittest.TestCase):
    def setUp(self):
        self.equipment = Equipment("EQP-001", "Kabel", "Kabel")

    def test_update_quantity(self):
        detail = self.equipment
        reservasi = Reservasi("RSV-001", None, datetime.now())
        reservasi.tambah_equipment(detail, 2)
        reservasi.update_equipment(detail, 4)
        self.assertEqual(reservasi.daftar_detail[0].quantity, 4)

    def test_quantity_nol_ditolak(self):
        with self.assertRaises(ValueError):
            Reservasi("RSV-001", None, datetime.now()).tambah_equipment(
                self.equipment, 0
            )

    def test_update_equipment_tidak_ditemukan(self):
        reservasi = Reservasi("RSV-001", None, datetime.now())
        with self.assertRaises(ValueError):
            reservasi.update_equipment(self.equipment, 1)
