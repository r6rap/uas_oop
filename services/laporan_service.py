import csv
import os


class LaporanService:
    def __init__(self, folder_laporan="laporan"):
        self.folder_laporan = folder_laporan
        os.makedirs(self.folder_laporan, exist_ok=True)

    def export_laporan_gudang_csv(self, daftar_equipment, nama_file="laporan_gudang.csv"):
        path = os.path.join(self.folder_laporan, nama_file)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Nama Equipment", "Kategori", "Stok Total", "Status", "Bobot"])
            for eq in daftar_equipment:
                kategori = eq.get_kategori() if hasattr(eq, "get_kategori") else "Umum"
                writer.writerow([eq.equipment_id, eq.nama, kategori, eq.stok_total, eq.status, eq.bobot])
        return path

    def export_laporan_denda_csv(self, daftar_denda, nama_file="laporan_denda.csv"):
        path = os.path.join(self.folder_laporan, nama_file)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID Denda", "ID Pengembalian", "Jenis Denda", "Nominal", "Status", "Catatan"])
            for d in daftar_denda:
                writer.writerow([
                    d.denda_id,
                    d.pengembalian.pengembalian_id,
                    d.get_jenis_denda(),
                    d.hitung_denda(),
                    d.status,
                    d.catatan,
                ])
        return path