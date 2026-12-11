import unittest
from datetime import datetime
from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment
from models.event import Event
from models.gudang import Gudang
from models.penanggung_jawab import PenanggungJawab
from models.penyerahan import Penyerahan
from models.priority_queue import PriorityQueue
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

    def test_status_waitlisted_tersedia(self):
        self.assertIn("Waitlisted", Reservasi.status_tersedia)

    def test_kunci_prioritas_dengan_dan_tanpa_event(self):
        reservasi_tanpa_event = Reservasi("RSV-002", None, datetime(2026, 11, 1))
        self.assertLess(
            self.reservasi.get_kunci_prioritas(),
            reservasi_tanpa_event.get_kunci_prioritas()
        )

    def test_prioritas_default_dan_validasi(self):
        self.assertEqual(self.reservasi.prioritas, "Sedang")
        self.reservasi.ubah_prioritas("tinggi")
        self.assertEqual(self.reservasi.prioritas, "Tinggi")
        with self.assertRaises(ValueError):
            self.reservasi.ubah_prioritas("Darurat")


class TestPriorityQueue(unittest.TestCase):
    def setUp(self):
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event_jauh = Event(
            "EVT-001", "Expo", "", "Informatika", "Aula",
            datetime(2026, 12, 20), datetime(2026, 12, 21), self.pj
        )
        self.event_dekat = Event(
            "EVT-002", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 5), datetime(2026, 12, 6), self.pj
        )

    def test_urutan_event_terdekat_lalu_fifo(self):
        pq = PriorityQueue()
        r_jauh = Reservasi("RSV-001", self.event_jauh, datetime(2026, 11, 1, 9, 0))
        r_dekat_kedua = Reservasi("RSV-002", self.event_dekat, datetime(2026, 11, 1, 10, 0))
        r_dekat_pertama = Reservasi("RSV-003", self.event_dekat, datetime(2026, 11, 1, 8, 0))
        pq.enqueue(r_jauh)
        pq.enqueue(r_dekat_kedua)
        pq.enqueue(r_dekat_pertama)

        self.assertEqual(len(pq), 3)
        self.assertIs(pq.peek(), r_dekat_pertama)
        self.assertIs(pq.dequeue(), r_dekat_pertama)
        self.assertIs(pq.dequeue(), r_dekat_kedua)
        self.assertIs(pq.dequeue(), r_jauh)
        self.assertTrue(pq.is_empty())

    def test_dequeue_kosong_dan_peek_kosong(self):
        pq = PriorityQueue()
        self.assertIsNone(pq.peek())
        with self.assertRaises(ValueError):
            pq.dequeue()

    def test_remove_to_list_dan_refresh_reschedule(self):
        pq = PriorityQueue()
        r1 = Reservasi("RSV-001", self.event_jauh, datetime(2026, 11, 1, 9, 0))
        r2 = Reservasi("RSV-002", self.event_dekat, datetime(2026, 11, 1, 10, 0))
        pq.enqueue(r1)
        pq.enqueue(r2)

        self.assertEqual(pq.to_list(), [r2, r1])
        self.assertEqual(len(pq), 2)

        self.event_jauh.reschedule(
            datetime(2026, 12, 1), datetime(2026, 12, 2)
        )
        pq.refresh()
        self.assertIs(pq.peek(), r1)
        self.assertTrue(pq.remove(r1))
        self.assertFalse(pq.remove(r1))
        self.assertEqual(pq.to_list(), [r2])

    def test_level_prioritas_tinggi_mengalahkan_event_dekat(self):
        pq = PriorityQueue()
        r_dekat_rendah = Reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0),
            prioritas="Rendah"
        )
        r_jauh_tinggi = Reservasi(
            "RSV-002", self.event_jauh, datetime(2026, 11, 1, 10, 0),
            prioritas="Tinggi"
        )
        r_jauh_sedang = Reservasi(
            "RSV-003", self.event_jauh, datetime(2026, 11, 1, 9, 0),
            prioritas="Sedang"
        )
        pq.enqueue(r_dekat_rendah)
        pq.enqueue(r_jauh_sedang)
        pq.enqueue(r_jauh_tinggi)

        self.assertEqual(
            pq.to_list(),
            [r_jauh_tinggi, r_jauh_sedang, r_dekat_rendah]
        )


class TestPenyerahan(unittest.TestCase):
    def setUp(self):
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event = Event(
            "EVT-001", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 1), datetime(2026, 12, 2), self.pj
        )
        self.reservasi = Reservasi(
            "RSV-001", self.event, datetime(2026, 11, 1), prioritas="Tinggi"
        )

    def test_penyerahan_mewarisi_dan_mengubah_prioritas(self):
        penyerahan = Penyerahan(
            "PNY-001", self.reservasi, datetime(2026, 11, 20)
        )
        self.assertEqual(penyerahan.prioritas, "Tinggi")
        penyerahan.ubah_prioritas("rendah")
        self.assertEqual(penyerahan.prioritas, "Rendah")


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
