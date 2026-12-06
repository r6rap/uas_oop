import unittest
from datetime import datetime
import os
import tempfile
from models.equipment import Equipment
from models.event import Event
from models.gudang import Gudang
from models.penanggung_jawab import PenanggungJawab
from services.event_service import EventService
from services.gudang_service import GudangService
from services.penyerahan_service import PenyerahanService
from services.reservasi_service import ReservasiService


class TestEventService(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.file_path = os.path.join(self.folder.name, "event.txt")
        self.service = EventService(self.file_path)
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.mulai = datetime(2026, 12, 1)
        self.selesai = datetime(2026, 12, 2)

    def tearDown(self):
        self.folder.cleanup()

    def test_buat_cari_dan_update(self):
        event = self.service.buat_event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            self.mulai, self.selesai, self.pj
        )
        self.assertIs(self.service.cari_event("EVT-001"), event)
        self.service.update_event("EVT-001", nama="Seminar OOP")
        self.assertEqual(event.nama, "Seminar OOP")

    def test_data_tidak_ditemukan(self):
        with self.assertRaises(ValueError):
            self.service.hapus_event("EVT-404")

    def test_hapus_mengubah_status(self):
        event = self.service.buat_event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            self.mulai, self.selesai, self.pj
        )
        self.service.hapus_event("EVT-001")
        self.assertEqual(event.status, "Cancelled")
        self.assertIsNone(self.service.cari_event("EVT-001"))

    def test_event_dimuat_dari_file_txt(self):
        self.service.buat_event(
            "EVT-001", "Seminar", "Acara kampus", "Informatika", "Aula",
            self.mulai, self.selesai, self.pj
        )
        service_baru = EventService(self.file_path)
        event = service_baru.cari_event("EVT-001")
        self.assertEqual(event.nama, "Seminar")
        self.assertEqual(event.penanggung_jawab.nim, "123")


class TestGudangService(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.file_path = os.path.join(self.folder.name, "equipment.csv")
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.service = GudangService(self.gudang, self.file_path)
        self.equipment = Equipment("EQP-001", "Kabel", "Kabel")
        self.service.tambah_equipment(self.equipment, 4)

    def tearDown(self):
        self.folder.cleanup()

    def test_cari_equipment(self):
        self.assertEqual(self.service.cari_equipment("kabel"), [self.equipment])

    def test_update_stok(self):
        self.service.update_stok(self.equipment, -1)
        self.assertEqual(self.gudang.daftar_equipment[self.equipment], 3)

    def test_stok_tidak_boleh_negatif(self):
        with self.assertRaises(ValueError):
            self.service.update_stok(self.equipment, -5)

    def test_stok_dimuat_dari_file_csv(self):
        gudang_baru = Gudang("GDG-001", "Gedung A")
        service_baru = GudangService(gudang_baru, self.file_path)
        equipment = service_baru.cari_equipment_id("EQP-001")
        self.assertEqual(gudang_baru.daftar_equipment[equipment], 4)


class TestReservasiService(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.event_file = os.path.join(self.folder.name, "event.txt")
        self.equipment_file = os.path.join(self.folder.name, "equipment.csv")
        self.reservasi_file = os.path.join(self.folder.name, "reservasi.json")
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event_service = EventService(self.event_file)
        self.event = self.event_service.buat_event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 1), datetime(2026, 12, 2), self.pj
        )
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.gudang_service = GudangService(
            self.gudang, self.equipment_file
        )
        self.service = ReservasiService(
            self.gudang_service, self.event_service, self.reservasi_file
        )
        self.equipment = Equipment("EQP-001", "Kabel", "Kabel")
        self.gudang_service.tambah_equipment(self.equipment, 3)
        self.reservasi = self.service.buat_reservasi(
            "RSV-001", self.event, datetime.now()
        )
        self.service.tambah_detail("RSV-001", self.equipment, 2)

    def tearDown(self):
        self.folder.cleanup()

    def test_stok_kurang_gagal_approved(self):
        self.reservasi.daftar_detail[0].quantity = 4
        with self.assertRaises(ValueError):
            self.service.ubah_status("RSV-001", "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.equipment], 3)

    def test_approved_mengurangi_stok_pasan(self):
        self.service.ubah_status("RSV-001", "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.equipment], 1)

    def test_cancelled_mengembalikan_stok(self):
        self.service.ubah_status("RSV-001", "Approved")
        self.service.batalkan_reservasi("RSV-001")
        self.assertEqual(self.gudang.daftar_equipment[self.equipment], 3)

    def test_equipment_maintenance_ditolak(self):
        self.equipment.status = "Maintenance"
        reservasi_baru = self.service.buat_reservasi(
            "RSV-002", self.event, datetime.now()
        )
        with self.assertRaises(ValueError):
            self.service.tambah_detail("RSV-002", self.equipment, 1)
        self.assertEqual(reservasi_baru.daftar_detail, [])

    def test_equipment_maintenance_sebelum_approved_ditolak(self):
        self.equipment.status = "Maintenance"
        with self.assertRaises(ValueError):
            self.service.ubah_status("RSV-001", "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.equipment], 3)

    def test_completed_mengembalikan_stok(self):
        self.service.ubah_status("RSV-001", "Approved")
        self.service.ubah_status("RSV-001", "Completed")
        self.assertEqual(self.gudang.daftar_equipment[self.equipment], 3)

    def test_reservasi_dimuat_dengan_referensi_dan_stok(self):
        self.service.ubah_status("RSV-001", "Approved")
        gudang_baru = Gudang("GDG-001", "Gedung A")
        gudang_service_baru = GudangService(
            gudang_baru, self.equipment_file
        )
        event_service_baru = EventService(self.event_file)
        service_baru = ReservasiService(
            gudang_service_baru, event_service_baru, self.reservasi_file
        )
        reservasi = service_baru.cari_reservasi("RSV-001")
        equipment = gudang_service_baru.cari_equipment_id("EQP-001")
        event = event_service_baru.cari_event("EVT-001")
        self.assertIs(reservasi.event, event)
        self.assertIs(reservasi.daftar_detail[0].equipment, equipment)
        self.assertEqual(reservasi.status, "Approved")
        self.assertEqual(gudang_baru.daftar_equipment[equipment], 1)

    def test_event_dihapus_tapi_reservasi_tetap_bisa_dimuat(self):
        self.event_service.hapus_event("EVT-001")
        event_service_baru = EventService(self.event_file)
        service_baru = ReservasiService(
            self.gudang_service, event_service_baru, self.reservasi_file
        )
        reservasi = service_baru.cari_reservasi("RSV-001")
        self.assertEqual(reservasi.event.event_id, "EVT-001")
        self.assertEqual(reservasi.event.nama, "Seminar")


class TestPenyerahanService(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.event_file = os.path.join(self.folder.name, "event.txt")
        self.equipment_file = os.path.join(self.folder.name, "equipment.csv")
        self.reservasi_file = os.path.join(self.folder.name, "reservasi.json")
        self.penyerahan_file = os.path.join(
            self.folder.name, "penyerahan.json"
        )
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event_service = EventService(self.event_file)
        self.event = self.event_service.buat_event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 1), datetime(2026, 12, 2), self.pj
        )
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.gudang_service = GudangService(
            self.gudang, self.equipment_file
        )
        self.equipment = Equipment("EQP-001", "Kabel", "Kabel")
        self.gudang_service.tambah_equipment(self.equipment, 3)
        self.reservasi_service = ReservasiService(
            self.gudang_service, self.event_service, self.reservasi_file
        )
        self.reservasi = self.reservasi_service.buat_reservasi(
            "RSV-001", self.event, datetime.now()
        )
        self.service = PenyerahanService(
            self.gudang_service, self.reservasi_service,
            self.penyerahan_file
        )

    def tearDown(self):
        self.folder.cleanup()

    def test_buat_tambah_detail_dan_ubah_status(self):
        penyerahan = self.service.buat_penyerahan(
            "PNY-001", self.reservasi, datetime(2026, 12, 1)
        )
        detail = self.service.tambah_detail(
            "PNY-001", self.equipment, 2
        )
        self.service.ubah_status("PNY-001", "Delivered")

        self.assertIs(self.service.cari_penyerahan("PNY-001"), penyerahan)
        self.assertEqual(penyerahan.list_equipment, [detail])
        self.assertEqual(penyerahan.status, "Delivered")

    def test_penyerahan_dimuat_dengan_referensi_asli(self):
        self.service.buat_penyerahan(
            "PNY-001", self.reservasi, datetime(2026, 12, 1)
        )
        self.service.tambah_detail("PNY-001", self.equipment, 2)

        service_baru = PenyerahanService(
            self.gudang_service, self.reservasi_service,
            self.penyerahan_file
        )
        penyerahan = service_baru.cari_penyerahan("PNY-001")
        self.assertIs(penyerahan.reservasi, self.reservasi)
        self.assertIs(
            penyerahan.list_equipment[0].equipment, self.equipment
        )
        self.assertEqual(penyerahan.list_equipment[0].quantity, 2)

    def test_equipment_tidak_aktif_ditolak(self):
        penyerahan = self.service.buat_penyerahan(
            "PNY-001", self.reservasi, datetime(2026, 12, 1)
        )
        self.equipment.status = "Maintenance"
        with self.assertRaises(ValueError):
            self.service.tambah_detail(
                penyerahan.penyerahan_id, self.equipment, 1
            )
        self.assertEqual(penyerahan.list_equipment, [])

    def test_equipment_di_luar_gudang_ditolak(self):
        self.service.buat_penyerahan(
            "PNY-001", self.reservasi, datetime(2026, 12, 1)
        )
        equipment_luar = Equipment("EQP-404", "Kursi", "Kursi")
        with self.assertRaises(ValueError):
            self.service.tambah_detail("PNY-001", equipment_luar, 1)


class TestEventRescheduleRule(unittest.TestCase):
    def setUp(self):
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event = Event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 1), datetime(2026, 12, 2), self.pj,
            "Completed"
        )

    def test_event_completed_tidak_bisa_reschedule(self):
        with self.assertRaises(ValueError):
            self.event.reschedule(datetime(2026, 12, 3), datetime(2026, 12, 4))
