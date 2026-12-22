import unittest
from datetime import datetime

from models.event import Event
from models.equipment import Equipment
from services.reservasi_service import ReservasiService
from services.penyerahan_service import PenyerahanService


class TestPenyerahanService(unittest.TestCase):
    def setUp(self):
        self.reservasi_service = ReservasiService()
        self.penyerahan_service = PenyerahanService()

        self.mic = Equipment(1, "Mic Wireless", stok_total=5, status="Active", bobot=3)
        self.proyektor = Equipment(2, "Proyektor", stok_total=3, status="Active", bobot=5)

        self.event = Event(
            event_id=1,
            nama="Seminar TI",
            deskripsi="Seminar tahunan",
            prodi="Informatika",
            lokasi="Auditorium",
            start_date=datetime(2026, 12, 10),
            end_date=datetime(2026, 12, 11),
            bobot_prioritas=10,
            status="Draft",
        )

        # Reservasi yang sudah Approved
        self.reservasi_ok = self.reservasi_service.buat_reservasi(self.event, "2026-12-01T09:00:00")
        self.reservasi_service.tambah_equipment_ke_reservasi(self.reservasi_ok.reservasi_id, self.mic, 3)
        self.reservasi_service.setujui_reservasi(self.reservasi_ok.reservasi_id)

        # Reservasi yang masih Pending
        self.reservasi_pending = self.reservasi_service.buat_reservasi(self.event, "2026-12-02T09:00:00")

    def test_buat_penyerahan_hanya_untuk_approved(self):
        with self.assertRaises(ValueError):
            self.penyerahan_service.buat_penyerahan(
                self.reservasi_pending, penerima="Budi", petugas="Admin Gudang"
            )

        p = self.penyerahan_service.buat_penyerahan(
            self.reservasi_ok, penerima="Budi", petugas="Admin Gudang", tanggal_penyerahan="2026-12-10T07:00:00"
        )
        self.assertEqual(p.status, "Pending")

    def test_catat_barang_dan_konfirmasi_penyerahan(self):
        p = self.penyerahan_service.buat_penyerahan(
            self.reservasi_ok, penerima="Budi", petugas="Admin Gudang"
        )

        # Tidak boleh konfirmasi kalau belum ada barang dicatat
        with self.assertRaises(ValueError):
            self.penyerahan_service.konfirmasi_penyerahan(p.penyerahan_id)

        # Tidak boleh serahkan barang yang tidak ada di reservasi
        with self.assertRaises(ValueError):
            self.penyerahan_service.catat_barang_diserahkan(p.penyerahan_id, self.proyektor, 1)

        # Tidak boleh serahkan melebihi jumlah reservasi (3)
        with self.assertRaises(ValueError):
            self.penyerahan_service.catat_barang_diserahkan(p.penyerahan_id, self.mic, 5)

        # Catat valid & konfirmasi
        self.penyerahan_service.catat_barang_diserahkan(p.penyerahan_id, self.mic, 3, kondisi_awal="Baik")
        self.penyerahan_service.konfirmasi_penyerahan(p.penyerahan_id)
        self.assertEqual(p.status, "Handed Over")

        # Tidak boleh batalkan jika sudah Handed Over
        with self.assertRaises(ValueError):
            self.penyerahan_service.batalkan_penyerahan(p.penyerahan_id)

    def test_batalkan_penyerahan_pending(self):
        p = self.penyerahan_service.buat_penyerahan(
            self.reservasi_ok, penerima="Budi", petugas="Admin Gudang"
        )
        self.penyerahan_service.batalkan_penyerahan(p.penyerahan_id)
        self.assertEqual(p.status, "Cancelled")


if __name__ == "__main__":
    unittest.main()