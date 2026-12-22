import unittest

from services.event_service import EventService


class TestEventService(unittest.TestCase):
    def setUp(self):
        self.service = EventService()

    def test_buat_event_success(self):
        event = self.service.buat_event(
            nama="Seminar AI",
            deskripsi="Seminar tentang AI",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        self.assertEqual(event.nama, "Seminar AI")
        self.assertEqual(event.status, "Draft")
        self.assertEqual(event.bobot_prioritas, 5)
        self.assertEqual(len(self.service.events), 1)

    def test_buat_event_invalid_date(self):
        with self.assertRaises(ValueError):
            self.service.buat_event(
                nama="Seminar AI",
                deskripsi="Seminar tentang AI",
                prodi="Informatika",
                lokasi="Aula",
                start_date="03-01-2025",
                end_date="02-01-2025",  # end < start
                bobot_prioritas=5
            )

    def test_update_event_success(self):
        event = self.service.buat_event(
            nama="Seminar AI",
            deskripsi="Seminar tentang AI",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        updated = self.service.update_event(
            event_id=event.event_id,
            nama="Seminar AI Update",
            lokasi="Ruang 101"
        )
        self.assertEqual(updated.nama, "Seminar AI Update")
        self.assertEqual(updated.lokasi, "Ruang 101")

    def test_update_event_invalid_status(self):
        event = self.service.buat_event(
            nama="Seminar AI",
            deskripsi="Seminar tentang AI",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        # Ubah status jadi Scheduled
        self.service.ubah_status_event(event.event_id, "Scheduled")
        with self.assertRaises(ValueError):
            self.service.update_event(
                event_id=event.event_id,
                nama="Tidak bisa update"
            )

    def test_ubah_status_event(self):
        event = self.service.buat_event(
            nama="Seminar AI",
            deskripsi="Seminar tentang AI",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        self.service.ubah_status_event(event.event_id, "Scheduled")
        self.assertEqual(event.status, "Scheduled")
        with self.assertRaises(ValueError):
            self.service.ubah_status_event(event.event_id, "TidakValid")

    def test_batalkan_event(self):
        event = self.service.buat_event(
            nama="Seminar AI",
            deskripsi="Seminar tentang AI",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        self.service.batalkan_event(event.event_id)
        self.assertEqual(event.status, "Cancelled")

    def test_hapus_event(self):
        event = self.service.buat_event(
            nama="Seminar AI",
            deskripsi="Seminar tentang AI",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        result = self.service.hapus_event(event.event_id)
        self.assertTrue(result)
        self.assertEqual(len(self.service.events), 0)

    def test_cari_event(self):
        self.service.buat_event(
            nama="Seminar AI",
            deskripsi="AI dan masa depan",
            prodi="Informatika",
            lokasi="Aula",
            start_date="01-01-2025",
            end_date="02-01-2025",
            bobot_prioritas=5
        )
        self.service.buat_event(
            nama="Workshop Python",
            deskripsi="Belajar Python",
            prodi="Informatika",
            lokasi="Lab",
            start_date="05-01-2025",
            end_date="06-01-2025",
            bobot_prioritas=3
        )
        hasil = self.service.cari_event("python")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].nama, "Workshop Python")

if __name__ == "__main__":
    unittest.main()
