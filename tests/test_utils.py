import unittest
from datetime import datetime
from unittest.mock import patch
from utils.helper import format_tanggal, generate_id, input_angka
from utils.helper import validasi_tanggal


class TestHelper(unittest.TestCase):
    def setUp(self):
        self.tanggal = datetime(2026, 11, 22)

    def test_validasi_tanggal_benar_dan_salah(self):
        self.assertEqual(validasi_tanggal("22-11-2026"), self.tanggal)
        self.assertIsNone(validasi_tanggal("31-02-2026"))

    def test_format_tanggal_dan_generate_id(self):
        self.assertEqual(format_tanggal(self.tanggal), "22-11-2026")
        self.assertEqual(generate_id("EVT", 1), "EVT-001")

    @patch("builtins.input", side_effect=["salah", "12"])
    def test_input_angka_mengulang_sampai_valid(self, input_palsu):
        with patch("builtins.print"):
            self.assertEqual(input_angka("Angka: "), 12)
