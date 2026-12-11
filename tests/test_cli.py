import os
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch
import gui
from main import kelola_penyerahan, kelola_reservasi
from models.equipment import Equipment
from models.gudang import Gudang
from models.penanggung_jawab import PenanggungJawab
from services.event_service import EventService
from services.gudang_service import GudangService
from services.penyerahan_service import PenyerahanService
from services.reservasi_service import ReservasiService


class TestCliDanGuiAntrean(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.event_file = os.path.join(self.folder.name, "event.txt")
        self.equipment_file = os.path.join(self.folder.name, "equipment.csv")
        self.reservasi_file = os.path.join(self.folder.name, "reservasi.json")
        self.pj = PenanggungJawab("123", "Ayu", "Informatika", "Teknik")
        self.event_service = EventService(self.event_file)
        self.gudang = Gudang("GDG-001", "Gedung A")
        self.gudang_service = GudangService(self.gudang, self.equipment_file)
        self.reservasi_service = ReservasiService(
            self.gudang_service, self.event_service, self.reservasi_file
        )
        self.kabel = Equipment("EQP-001", "Kabel", "Kabel HDMI")
        self.gudang_service.tambah_equipment(self.kabel, 2)
        self.event_jauh = self.event_service.buat_event(
            "EVT-001", "Expo", "", "Informatika", "Aula",
            datetime(2026, 12, 20), datetime(2026, 12, 21), self.pj
        )
        self.event_dekat = self.event_service.buat_event(
            "EVT-002", "Seminar", "", "Informatika", "Aula",
            datetime(2026, 12, 5), datetime(2026, 12, 6), self.pj
        )

    def tearDown(self):
        self.folder.cleanup()

    def test_cli_lihat_dan_proses_antrean_serta_waitlist(self):
        r_jauh = self.reservasi_service.buat_reservasi(
            "RSV-001", self.event_jauh, datetime(2026, 11, 1, 8, 0)
        )
        self.reservasi_service.tambah_detail("RSV-001", self.kabel, 2)
        r_dekat = self.reservasi_service.buat_reservasi(
            "RSV-002", self.event_dekat, datetime(2026, 11, 1, 9, 0)
        )
        self.reservasi_service.tambah_detail("RSV-002", self.kabel, 2)

        with patch("builtins.input", side_effect=["7", "9", "9", "8", "12", "0"]), \
             patch("builtins.print"):
            kelola_reservasi(
                self.reservasi_service, self.event_service,
                self.gudang_service, 3
            )

        self.assertEqual(r_dekat.status, "Approved")
        self.assertEqual(r_jauh.status, "Waitlisted")

    def test_cli_proses_semua_dan_ajukan_persetujuan(self):
        r1 = self.reservasi_service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0)
        )
        self.reservasi_service.tambah_detail("RSV-001", self.kabel, 2)
        r2 = self.reservasi_service.buat_reservasi(
            "RSV-002", self.event_jauh, datetime(2026, 11, 1, 9, 0)
        )
        self.reservasi_service.tambah_detail("RSV-002", self.kabel, 1)

        with patch("builtins.input", side_effect=["10", "11", "RSV-002", "0"]), \
             patch("builtins.print"):
            kelola_reservasi(
                self.reservasi_service, self.event_service,
                self.gudang_service, 3
            )

        self.assertEqual(r1.status, "Approved")
        self.assertEqual(r2.status, "Waitlisted")

    def test_gui_format_daftar_antrean_dan_atribut_kelas(self):
        r1 = self.reservasi_service.buat_reservasi(
            "RSV-001", self.event_dekat, datetime(2026, 11, 1, 8, 0)
        )
        self.reservasi_service.tambah_detail("RSV-001", self.kabel, 2)
        teks = gui.AplikasiEventEquipment.format_daftar_antrean(
            None, [r1], "Kosong"
        )
        self.assertIn("#1 [Sedang] | RSV-001 | Seminar", teks)
        self.assertIn("Kabel x 2", teks)
        self.assertEqual(
            gui.AplikasiEventEquipment.format_daftar_antrean(None, [], "Kosong"),
            "Kosong"
        )
        self.assertTrue(hasattr(gui.AplikasiEventEquipment, "buat_tab_antrean"))
        self.assertTrue(hasattr(gui.AplikasiEventEquipment, "buat_tab_penyerahan"))
        self.assertTrue(hasattr(gui.AplikasiEventEquipment, "ubah_prioritas_reservasi"))
        self.assertTrue(hasattr(gui.AplikasiEventEquipment, "proses_penyerahan_berikutnya"))

    def test_cli_ubah_prioritas_dan_kelola_penyerahan(self):
        r1 = self.reservasi_service.buat_reservasi(
            "RSV-001", self.event_jauh, datetime(2026, 11, 1, 8, 0)
        )
        with patch("builtins.input", side_effect=["13", "RSV-001", "Tinggi", "0"]), \
             patch("builtins.print"):
            kelola_reservasi(
                self.reservasi_service, self.event_service,
                self.gudang_service, 2
            )
        self.assertEqual(r1.prioritas, "Tinggi")

        penyerahan_file = os.path.join(self.folder.name, "penyerahan.json")
        penyerahan_service = PenyerahanService(
            self.gudang_service, self.reservasi_service, penyerahan_file
        )
        with patch(
            "builtins.input",
            side_effect=["1", "RSV-001", "", "4", "6", "PNY-001", "Sedang", "5", "0"]
        ), patch("builtins.print"):
            kelola_penyerahan(
                penyerahan_service, self.reservasi_service,
                self.gudang_service, 1
            )

        penyerahan = penyerahan_service.cari_penyerahan("PNY-001")
        self.assertIsNotNone(penyerahan)
        self.assertEqual(penyerahan.prioritas, "Sedang")
        self.assertEqual(penyerahan.status, "Delivered")
