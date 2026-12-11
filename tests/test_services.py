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


class TestReservasiPriorityQueue(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.event_file = os.path.join(self.folder.name, "event.txt")
        self.equipment_file = os.path.join(self.folder.name, "equipment.csv")
        self.reservasi_file = os.path.join(self.folder.name, "reservasi.json")
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event_service = EventService(self.event_file)
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.gudang_service = GudangService(
            self.gudang, self.equipment_file
        )
        self.service = ReservasiService(
            self.gudang_service, self.event_service, self.reservasi_file
        )
        self.kabel = Equipment("EQP-001", "Kabel", "Kabel HDMI")
        self.proyektor = Equipment("EQP-002", "Proyektor", "Proyektor LCD")
        self.gudang_service.tambah_equipment(self.kabel, 3)
        self.gudang_service.tambah_equipment(self.proyektor, 1)

        self.event_jauh = self.event_service.buat_event(
            "EVT-001", "Expo", "", "Informatika", "Aula",
            datetime(2026, 12, 20), datetime(2026, 12, 21), self.pj
        )
        self.event_dekat = self.event_service.buat_event(
            "EVT-002", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 5), datetime(2026, 12, 6), self.pj
        )
        self.event_tengah = self.event_service.buat_event(
            "EVT-003", "Workshop", "", "Informatika", "Lab",
            datetime(2026, 12, 10), datetime(2026, 12, 11), self.pj
        )

    def tearDown(self):
        self.folder.cleanup()

    def test_antrean_pending_terurut_event_terdekat_lalu_fifo(self):
        r1 = self.service.buat_reservasi(
            "RSV-001", self.event_jauh, datetime(2026, 11, 1, 8, 0)
        )
        r2 = self.service.buat_reservasi(
            "RSV-002", self.event_dekat, datetime(2026, 11, 1, 10, 0)
        )
        r3 = self.service.buat_reservasi(
            "RSV-003", self.event_dekat, datetime(2026, 11, 1, 9, 0)
        )
        r4 = self.service.buat_reservasi(
            "RSV-004", self.event_tengah, datetime(2026, 11, 1, 7, 0)
        )

        self.assertEqual(
            self.service.lihat_antrean_prioritas(False),
            [r3, r2, r4, r1]
        )
        self.assertIs(self.service.reservasi_prioritas_teratas(), r3)

    def test_reschedule_memperbarui_urutan_antrean(self):
        r_jauh = self.service.buat_reservasi(
            "RSV-001", self.event_jauh, datetime(2026, 11, 1, 8, 0)
        )
        r_dekat = self.service.buat_reservasi(
            "RSV-002", self.event_dekat, datetime(2026, 11, 1, 9, 0)
        )
        self.event_jauh.reschedule(
            datetime(2026, 12, 1), datetime(2026, 12, 2)
        )
        self.assertEqual(
            self.service.lihat_antrean_prioritas(False),
            [r_jauh, r_dekat]
        )

    def test_proses_antrean_berikutnya_dan_waitlist_saat_stok_kurang(self):
        r_jauh = self.service.buat_reservasi(
            "RSV-001", self.event_jauh, datetime(2026, 11, 1, 8, 0)
        )
        self.service.tambah_detail("RSV-001", self.kabel, 2)

        r_dekat = self.service.buat_reservasi(
            "RSV-002", self.event_dekat, datetime(2026, 11, 1, 9, 0)
        )
        self.service.tambah_detail("RSV-002", self.kabel, 2)

        hasil_1 = self.service.proses_antrean_berikutnya()
        self.assertIs(hasil_1, r_dekat)
        self.assertEqual(r_dekat.status, "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.kabel], 1)

        hasil_2 = self.service.proses_antrean_berikutnya()
        self.assertIs(hasil_2, r_jauh)
        self.assertEqual(r_jauh.status, "Waitlisted")
        self.assertEqual(self.service.lihat_waitlist(False), [r_jauh])
        self.assertEqual(self.service.lihat_antrean_prioritas(False), [])

        with self.assertRaises(ValueError):
            self.service.proses_antrean_berikutnya()

    def test_proses_semua_antrean_cegah_starvation_dan_izinkan_item_lain(self):
        r_dekat = self.service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 9, 0)
        )
        self.service.tambah_detail("RSV-001", self.kabel, 5)

        r_tengah = self.service.buat_reservasi(
            "RSV-002", self.event_tengah, datetime(2026, 11, 1, 8, 0)
        )
        self.service.tambah_detail("RSV-002", self.kabel, 2)

        r_jauh = self.service.buat_reservasi(
            "RSV-003", self.event_jauh, datetime(2026, 11, 1, 7, 0)
        )
        self.service.tambah_detail("RSV-003", self.proyektor, 1)

        self.service.proses_semua_antrean()
        self.assertEqual(r_dekat.status, "Waitlisted")
        self.assertEqual(r_tengah.status, "Waitlisted")
        self.assertEqual(r_jauh.status, "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.kabel], 3)
        self.assertEqual(self.gudang.daftar_equipment[self.proyektor], 0)

    def test_waitlist_otomatis_approved_saat_reservasi_selesai_atau_batal(self):
        r_aktif = self.service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0)
        )
        self.service.tambah_detail("RSV-001", self.kabel, 3)

        r_tunggu_1 = self.service.buat_reservasi(
            "RSV-002", self.event_tengah, datetime(2026, 11, 1, 9, 0)
        )
        self.service.tambah_detail("RSV-002", self.kabel, 2)

        r_tunggu_2 = self.service.buat_reservasi(
            "RSV-003", self.event_jauh, datetime(2026, 11, 1, 10, 0)
        )
        self.service.tambah_detail("RSV-003", self.kabel, 2)

        self.service.proses_semua_antrean()
        self.assertEqual(r_aktif.status, "Approved")
        self.assertEqual(r_tunggu_1.status, "Waitlisted")
        self.assertEqual(r_tunggu_2.status, "Waitlisted")

        self.service.ubah_status("RSV-001", "Completed")
        self.assertEqual(r_tunggu_1.status, "Approved")
        self.assertEqual(r_tunggu_2.status, "Waitlisted")
        self.assertEqual(self.gudang.daftar_equipment[self.kabel], 1)

        self.service.batalkan_reservasi("RSV-002")
        self.assertEqual(r_tunggu_2.status, "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.kabel], 1)
        self.assertEqual(self.service.lihat_waitlist(False), [])

    def test_waitlist_otomatis_approved_saat_stok_gudang_bertambah(self):
        r_tunggu = self.service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0)
        )
        self.service.tambah_detail("RSV-001", self.kabel, 5)
        self.service.ajukan_persetujuan("RSV-001")
        self.assertEqual(r_tunggu.status, "Waitlisted")

        self.gudang_service.update_stok(self.kabel, 2)
        self.assertEqual(r_tunggu.status, "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.kabel], 0)

    def test_waitlist_dibatalkan_membuka_blokir_waitlist_berikutnya(self):
        r_prioritas = self.service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0)
        )
        self.service.tambah_detail("RSV-001", self.kabel, 5)

        r_berikutnya = self.service.buat_reservasi(
            "RSV-002", self.event_jauh, datetime(2026, 11, 1, 9, 0)
        )
        self.service.tambah_detail("RSV-002", self.kabel, 2)

        self.service.proses_semua_antrean()
        self.assertEqual(r_prioritas.status, "Waitlisted")
        self.assertEqual(r_berikutnya.status, "Waitlisted")

        self.service.batalkan_reservasi("RSV-001")
        self.assertEqual(r_berikutnya.status, "Approved")
        self.assertEqual(self.gudang.daftar_equipment[self.kabel], 1)

    def test_antrean_dan_waitlist_dimuat_ulang_dari_json(self):
        self.service.buat_reservasi(
            "RSV-001", self.event_jauh, datetime(2026, 11, 1, 8, 0)
        )
        self.service.tambah_detail("RSV-001", self.kabel, 5)
        self.service.ajukan_persetujuan("RSV-001")

        self.service.buat_reservasi(
            "RSV-002", self.event_dekat, datetime(2026, 11, 1, 9, 0)
        )

        gudang_baru = Gudang("GDG-001", "Gedung A")
        gudang_service_baru = GudangService(gudang_baru, self.equipment_file)
        event_service_baru = EventService(self.event_file)
        service_baru = ReservasiService(
            gudang_service_baru, event_service_baru, self.reservasi_file
        )

        self.assertEqual(
            [r.reservasi_id for r in service_baru.lihat_antrean_prioritas(False)],
            ["RSV-002"]
        )
        self.assertEqual(
            [r.reservasi_id for r in service_baru.lihat_waitlist(False)],
            ["RSV-001"]
        )

    def test_level_prioritas_mengalahkan_tanggal_event_dan_bisa_diubah(self):
        r_dekat_sedang = self.service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0),
            prioritas="Sedang"
        )
        r_jauh_tinggi = self.service.buat_reservasi(
            "RSV-002", self.event_jauh, datetime(2026, 11, 1, 9, 0),
            prioritas="Tinggi"
        )
        r_tengah_rendah = self.service.buat_reservasi(
            "RSV-003", self.event_tengah, datetime(2026, 11, 1, 7, 0),
            prioritas="Rendah"
        )

        self.assertEqual(
            self.service.lihat_antrean_prioritas(False),
            [r_jauh_tinggi, r_dekat_sedang, r_tengah_rendah]
        )

        self.service.ubah_prioritas("RSV-003", "Tinggi")
        self.assertEqual(
            self.service.lihat_antrean_prioritas(False),
            [r_tengah_rendah, r_jauh_tinggi, r_dekat_sedang]
        )


class TestPenyerahanPriorityQueue(unittest.TestCase):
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
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.gudang_service = GudangService(self.gudang, self.equipment_file)
        self.reservasi_service = ReservasiService(
            self.gudang_service, self.event_service, self.reservasi_file
        )
        self.service = PenyerahanService(
            self.gudang_service, self.reservasi_service, self.penyerahan_file
        )
        self.event_dekat = self.event_service.buat_event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 5), datetime(2026, 12, 6), self.pj
        )
        self.event_jauh = self.event_service.buat_event(
            "EVT-002", "Expo", "", "Informatika", "Aula",
            datetime(2026, 12, 20), datetime(2026, 12, 21), self.pj
        )
        self.r_dekat = self.reservasi_service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0),
            prioritas="Sedang"
        )
        self.r_jauh = self.reservasi_service.buat_reservasi(
            "RSV-002", self.event_jauh, datetime(2026, 11, 1, 9, 0),
            prioritas="Tinggi"
        )

    def tearDown(self):
        self.folder.cleanup()

    def test_antrean_penyerahan_prioritas_dan_proses(self):
        p_sedang = self.service.buat_penyerahan(
            "PNY-001", self.r_dekat, datetime(2026, 11, 10, 8, 0)
        )
        p_tinggi = self.service.buat_penyerahan(
            "PNY-002", self.r_jauh, datetime(2026, 11, 10, 9, 0)
        )
        self.assertEqual(
            self.service.lihat_antrean_penyerahan(False),
            [p_tinggi, p_sedang]
        )
        self.assertIs(self.service.penyerahan_prioritas_teratas(), p_tinggi)

        diproses = self.service.proses_penyerahan_berikutnya()
        self.assertIs(diproses, p_tinggi)
        self.assertEqual(p_tinggi.status, "Delivered")
        self.assertEqual(
            self.service.lihat_antrean_penyerahan(False),
            [p_sedang]
        )

    def test_ubah_prioritas_dan_muat_ulang_penyerahan(self):
        p1 = self.service.buat_penyerahan(
            "PNY-001", self.r_dekat, datetime(2026, 11, 10, 8, 0),
            prioritas="Rendah"
        )
        p2 = self.service.buat_penyerahan(
            "PNY-002", self.r_jauh, datetime(2026, 11, 10, 9, 0),
            prioritas="Sedang"
        )
        self.service.ubah_prioritas("PNY-001", "Tinggi")

        service_baru = PenyerahanService(
            self.gudang_service, self.reservasi_service, self.penyerahan_file
        )
        antrean = service_baru.lihat_antrean_penyerahan(False)
        self.assertEqual([p.penyerahan_id for p in antrean], ["PNY-001", "PNY-002"])
        self.assertEqual(antrean[0].prioritas, "Tinggi")
        self.assertEqual(p1.prioritas, "Tinggi")
        self.assertEqual(p2.prioritas, "Sedang")
