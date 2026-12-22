import unittest
from datetime import datetime

from models.event import Event
from models.equipment import Equipment
from services.reservasi_service import ReservasiService
from services.pengembalian_service import PengembalianService
from services.denda_service import DendaService


class TestDendaService(unittest.TestCase):
    def setUp(self):
        self.reservasi_service = ReservasiService()
        self.pengembalian_service = PengembalianService()
        self.denda_service = DendaService()

        self.mic = Equipment(1, "Mic Wireless", stok_total=5, status="Active", bobot=3)
        self.event = Event(
            event_id=1,
            nama="Konser Kampus",
            deskripsi="Acara musik",
            prodi="Seni",
            lokasi="Lapangan",
            start_date=datetime(2026, 12, 10),
            end_date=datetime(2026, 12, 11),
            bobot_prioritas=8,
            status="Draft",
        )

        self.reservasi = self.reservasi_service.buat_reservasi(self.event, "2026-12-01T08:00:00")
        self.reservasi_service.tambah_equipment_ke_reservasi(self.reservasi.reservasi_id, self.mic, 2)
        self.reservasi_service.setujui_reservasi(self.reservasi.reservasi_id)

        # Pengembalian terlambat 2 hari (13 Des vs 11 Des)
        self.pengembalian_telat = self.pengembalian_service.buat_pengembalian(
            self.reservasi, tanggal_kembali=datetime(2026, 12, 13)
        )

    def test_denda_keterlambatan(self):
        denda = self.denda_service.buat_denda_keterlambatan(
            self.pengembalian_telat, tarif_per_hari=50000
        )
        self.assertEqual(denda.get_jenis_denda(), "Keterlambatan")
        self.assertEqual(denda.nominal, 100000)  # 2 hari * 50.000
        self.assertEqual(denda.status, "Belum Lunas")

    def test_denda_keterlambatan_ditolak_jika_tidak_telat(self):
        p_tepat = self.pengembalian_service.buat_pengembalian(
            self.reservasi, tanggal_kembali=datetime(2026, 12, 11)
        )
        with self.assertRaises(ValueError):
            self.denda_service.buat_denda_keterlambatan(p_tepat, tarif_per_hari=50000)

    def test_denda_kerusakan_dan_kehilangan_serta_total(self):
        d1 = self.denda_service.buat_denda_keterlambatan(self.pengembalian_telat, tarif_per_hari=50000)  # 100.000
        d2 = self.denda_service.buat_denda_kerusakan(self.pengembalian_telat, self.mic, 1, 75000)        # 75.000
        d3 = self.denda_service.buat_denda_kehilangan(self.pengembalian_telat, self.mic, 1, 300000)      # 300.000

        total = self.denda_service.hitung_total_denda_belum_lunas(self.pengembalian_telat.pengembalian_id)
        self.assertEqual(total, 475000)

        # Lunasi denda keterlambatan -> sisa belum lunas jadi 375.000
        self.denda_service.lunasi_denda(d1.denda_id)
        self.assertEqual(d1.status, "Lunas")
        sisa = self.denda_service.hitung_total_denda_belum_lunas(self.pengembalian_telat.pengembalian_id)
        self.assertEqual(sisa, 375000)

        # Denda yang sudah lunas tidak bisa dibatalkan
        with self.assertRaises(ValueError):
            self.denda_service.batalkan_denda(d1.denda_id)


if __name__ == "__main__":
    unittest.main()