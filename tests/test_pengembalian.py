import unittest
from datetime import datetime

from models.event import Event
from models.equipment import Equipment
from services.reservasi_service import ReservasiService
from services.pengembalian_service import PengembalianService


class TestPengembalianService(unittest.TestCase):
    def setUp(self):
        self.reservasi_service = ReservasiService()
        self.pengembalian_service = PengembalianService()

        self.mic = Equipment(1, "Mic Wireless", stok_total=5, status="Active", bobot=3)
        self.proyektor = Equipment(2, "Proyektor", stok_total=3, status="Active", bobot=5)

        self.event = Event(
            event_id=1,
            nama="Workshop Desain",
            deskripsi="UI/UX",
            prodi="DKV",
            lokasi="Ruang 201",
            start_date=datetime(2026, 12, 10),
            end_date=datetime(2026, 12, 11),
            bobot_prioritas=5,
            status="Draft",
        )

        self.reservasi = self.reservasi_service.buat_reservasi(self.event, "2026-12-01T10:00:00")
        self.reservasi_service.tambah_equipment_ke_reservasi(self.reservasi.reservasi_id, self.mic, 4)
        self.reservasi_service.setujui_reservasi(self.reservasi.reservasi_id)

    def test_pengembalian_tepat_waktu_dan_selesai(self):
        p = self.pengembalian_service.buat_pengembalian(
            self.reservasi, tanggal_kembali=datetime(2026, 12, 11)
        )
        self.assertFalse(p.is_terlambat())
        self.assertEqual(p.hitung_hari_terlambat(), 0)

        self.pengembalian_service.catat_barang_kembali(p.pengembalian_id, self.mic, 4, kondisi="Baik")
        self.assertFalse(p.ada_kerusakan_atau_hilang())

        self.pengembalian_service.verifikasi_pengembalian(p.pengembalian_id)
        self.assertEqual(p.status, "Verified")

        self.pengembalian_service.selesaikan_pengembalian(p.pengembalian_id)
        self.assertEqual(p.status, "Completed")
        self.assertEqual(self.reservasi.status, "Completed")

    def test_pengembalian_terlambat_dan_barang_rusak(self):
        # Kembali tanggal 14 Des (terlambat 3 hari dari 11 Des)
        p = self.pengembalian_service.buat_pengembalian(
            self.reservasi, tanggal_kembali="2026-12-14T10:00:00"
        )
        self.assertTrue(p.is_terlambat())
        self.assertEqual(p.hitung_hari_terlambat(), 3)

        self.pengembalian_service.catat_barang_kembali(p.pengembalian_id, self.mic, 3, kondisi="Baik")
        self.pengembalian_service.catat_barang_kembali(p.pengembalian_id, self.mic, 1, kondisi="Rusak", catatan="Mati total")
        self.assertTrue(p.ada_kerusakan_atau_hilang())

    def test_validasi_barang_dan_jumlah_kembali(self):
        p = self.pengembalian_service.buat_pengembalian(self.reservasi, datetime(2026, 12, 11))

        # Equipment tidak ada di reservasi
        with self.assertRaises(ValueError):
            self.pengembalian_service.catat_barang_kembali(p.pengembalian_id, self.proyektor, 1)

        # Jumlah kembali melebihi jumlah pinjam (4)
        with self.assertRaises(ValueError):
            self.pengembalian_service.catat_barang_kembali(p.pengembalian_id, self.mic, 6)


if __name__ == "__main__":
    unittest.main()