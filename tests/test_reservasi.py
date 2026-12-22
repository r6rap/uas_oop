import unittest
from datetime import datetime

from models.event import Event
from models.equipment import Equipment
from services.event_service import EventService
from services.reservasi_service import ReservasiService
from services.gudang_service import GudangService


class TestReservasiService(unittest.TestCase):
    def setUp(self):
        self.event_service = EventService()
        self.gudang_service = GudangService()
                
        self.service = ReservasiService()

        # Data Equipment (dengan atribut bobot per unit)
        self.mic = Equipment(1, "Mic Wireless", stok_total=5, status="Active", bobot=3)
        self.proyektor = Equipment(2, "Proyektor", stok_total=3, status="Active", bobot=5)
        self.kursi = Equipment(3, "Kursi Lipat", stok_total=50, status="Active", bobot=1)
        self.speaker_rusak = Equipment(4, "Speaker Besar", stok_total=2, status="Maintenance", bobot=4)
        self.meja_nonaktif = Equipment(5, "Meja Lipat", stok_total=10, status="Inactive", bobot=2)

        # Data Event
        self.event_a = Event(
            event_id=1,
            nama="Seminar Nasional",
            deskripsi="Seminar TI",
            prodi="Informatika",
            lokasi="Auditorium",
            start_date=datetime(2026, 12, 9),
            end_date=datetime(2026, 12, 9),
            bobot_prioritas=10,
            status="Draft",
        )
        self.event_b = Event(
            event_id=2,
            nama="Workshop Desain",
            deskripsi="Workshop UI/UX",
            prodi="DKV",
            lokasi="Ruang 201",
            start_date=datetime(2026, 12, 9),  # Bentrok dengan Event A
            end_date=datetime(2026, 12, 9),
            bobot_prioritas=10,
            status="Draft",
        )
        self.event_c = Event(
            event_id=3,
            nama="Rapat Himpunan",
            deskripsi="Rapat rutin",
            prodi="Informatika",
            lokasi="Ruang 101",
            start_date=datetime(2026, 12, 15),  # Tidak bentrok
            end_date=datetime(2026, 12, 15),
            bobot_prioritas=2,
            status="Draft",
        )

    def test_buat_dan_tambah_equipment_berhasil(self):
        res = self.service.buat_reservasi(self.event_a, "2026-12-04T09:00:00")
        self.service.tambah_equipment_ke_reservasi(res.reservasi_id, self.mic, 2)
        self.service.tambah_equipment_ke_reservasi(res.reservasi_id, self.proyektor, 1)

        self.assertEqual(res.status, "Pending")
        self.assertEqual(len(res.detail_items), 2)

    def test_tambah_equipment_jumlah_tidak_valid(self):
        res = self.service.buat_reservasi(self.event_a)
        with self.assertRaises(ValueError):
            self.service.tambah_equipment_ke_reservasi(res.reservasi_id, self.mic, 0)
        with self.assertRaises(ValueError):
            self.service.tambah_equipment_ke_reservasi(res.reservasi_id, self.mic, -3)

    def test_tambah_equipment_maintenance_atau_inactive_ditolak(self):
        res = self.service.buat_reservasi(self.event_a)
        with self.assertRaises(ValueError):
            self.service.tambah_equipment_ke_reservasi(res.reservasi_id, self.speaker_rusak, 1)
        with self.assertRaises(ValueError):
            self.service.tambah_equipment_ke_reservasi(res.reservasi_id, self.meja_nonaktif, 2)

    def test_cek_ketersediaan_dan_setujui_reservasi(self):
        # Event A pinjam 4 mic (stok total 5) dan di-approve
        res_a = self.service.buat_reservasi(self.event_a, "2026-12-04T08:00:00")
        self.service.tambah_equipment_ke_reservasi(res_a.reservasi_id, self.mic, 4)
        self.service.setujui_reservasi(res_a.reservasi_id)

        # Sisa mic pada tanggal bentrok (9 Des) harus 1
        sisa_bentrok = self.service.cek_ketersediaan(
            self.mic, self.event_b.start_date, self.event_b.end_date
        )
        self.assertEqual(sisa_bentrok, 1)

        # Sisa mic pada tanggal tidak bentrok (15 Des) harus tetap 5
        sisa_aman = self.service.cek_ketersediaan(
            self.mic, self.event_c.start_date, self.event_c.end_date
        )
        self.assertEqual(sisa_aman, 5)

        # Event B (tanggal sama) coba pinjam 3 mic -> harus gagal
        res_b = self.service.buat_reservasi(self.event_b, "2026-12-06T10:00:00")
        self.service.tambah_equipment_ke_reservasi(res_b.reservasi_id, self.mic, 3)
        with self.assertRaises(ValueError):
            self.service.setujui_reservasi(res_b.reservasi_id)

        # Event C (tanggal beda) pinjam 5 mic -> harus berhasil
        res_c = self.service.buat_reservasi(self.event_c, "2026-12-07T10:00:00")
        self.service.tambah_equipment_ke_reservasi(res_c.reservasi_id, self.mic, 5)
        self.service.setujui_reservasi(res_c.reservasi_id)
        self.assertEqual(res_c.status, "Approved")

    def test_priority_queue_bobot_dan_fifo(self):
        # Res A: bobot_event (10) + 2 mic (2*3=6) = 16, masuk 4 Des
        res_a = self.service.buat_reservasi(self.event_a, "2026-12-04T09:00:00")
        self.service.tambah_equipment_ke_reservasi(res_a.reservasi_id, self.mic, 2)

        # Res B: bobot_event (10) + 2 mic (2*3=6) = 16 (SERI dengan A), masuk 6 Des (lebih telat)
        res_b = self.service.buat_reservasi(self.event_b, "2026-12-06T09:00:00")
        self.service.tambah_equipment_ke_reservasi(res_b.reservasi_id, self.mic, 2)

        # Res C: bobot_event (2) + 3 proyektor (3*5=15) + 10 kursi (10*1=10) = 27 (TERTINGGI), masuk 8 Des
        res_c = self.service.buat_reservasi(self.event_c, "2026-12-08T09:00:00")
        self.service.tambah_equipment_ke_reservasi(res_c.reservasi_id, self.proyektor, 3)
        self.service.tambah_equipment_ke_reservasi(res_c.reservasi_id, self.kursi, 10)

        queue = self.service.get_priority_queue()
        urutan_id = [r.reservasi_id for r in queue]

        # Urutan yang diharapkan:
        # 1. res_c (bobot 27 - paling tinggi)
        # 2. res_a (bobot 16 - seri dengan B, tapi reservasi lebih dulu 4 Des)
        # 3. res_b (bobot 16 - reservasi lebih belakangan 6 Des)
        self.assertEqual(urutan_id, [res_c.reservasi_id, res_a.reservasi_id, res_b.reservasi_id])


if __name__ == "__main__":
    unittest.main()