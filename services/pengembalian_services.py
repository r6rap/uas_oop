import json
import os
from datetime import datetime
from models.pengembalian import Pengembalian

class PengembalianServices:
    def __init__ (self, reservasi_service, file_path="pengembalian.json"):
        self.reservasi_service = reservasi_service
        self.file_path = file_path
        self.daftar_pengembalian = []
        self.muat_pengembalian()

    def muat_pengembalian(self):
        if not os.path.exists(self.file_path):
            return
        with open(self.file_path, "r", encoding="utf-8") as file:
            data_pengembalian = json.load(file)

        for data in data_pengembalian:
            reservasi = self.reservasi_service.cari_reservasi(data["reservasi_id"])
            if reservasi is None:
                raise ValueError("Reservasi pengembalian tidak ditemukan")
            self.daftar_pengembalian.append(Pengembalian(data["pengembalian_id"], reservasi, datetime.fromisoformat(data["tanggal_pengembalian"]), data["status"]))

    def simpan_pengembalian(self):
        data_pengembalian = []
        for p in self.daftar_pengembalian:
            data_pengembalian.append({"pengembalian_id": p.pengembalian_id,
                                      "reservasi_id": p.reservasi.reservasi_id,
                                      "tanggal_pengembalian": p.tanggal_pengembalian.isoformat(),
                                      "status": p.status})

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data_pengembalian, file, ensure_ascii=False, indent=2)

    def buat_pengembalian(self, pengembalian_id, reservasi, tanggal_pengembalian):
        reservasi_terdaftar = self.reservasi_service.cari_reservasi(reservasi.reservasi_id)
        if reservasi_terdaftar is None:
            raise ValueError("Reservasi tidak ditemukan")
        pengembalian = Pengembalian(pengembalian_id, reservasi_terdaftar, tanggal_pengembalian)
        self.daftar_pengembalian.append(pengembalian)
        self.simpan_pengembalian()
        return pengembalian

    def cari_pengembalian(self, pengembalian_id):
        for pengembalian in self.daftar_pengembalian:
            if pengembalian.pengembalian_id == pengembalian_id:
                return pengembalian
        return None

    def list_pengembalian(self):
        for p in self.daftar_pengembalian:
            print(f"{p.pengembalian_id} - {p.reservasi.reservasi_id} - {p.status}")
        return self.daftar_pengembalian

    def ubah_status(self, pengembalian_id, status_baru):
        pengembalian = self.cari_pengembalian(pengembalian_id)
        if pengembalian is None:
            raise ValueError("Data tidak ditemukan")
        pengembalian.ubah_status(status_baru)
        self.simpan_pengembalian()
        return pengembalian