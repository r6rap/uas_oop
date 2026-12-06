import json
import os
from datetime import datetime
from models.detail_reservasi import DetailReservasi
from models.penyerahan import Penyerahan


class PenyerahanService:
    def __init__(
        self, gudang_service, reservasi_service,
        file_path="penyerahan.json"
    ):
        self.gudang_service = gudang_service
        self.reservasi_service = reservasi_service
        self.file_path = file_path
        self.daftar_penyerahan = []
        self.muat_penyerahan()

    def muat_penyerahan(self):
        if not os.path.exists(self.file_path):
            return
        with open(self.file_path, "r", encoding="utf-8") as file:
            data_penyerahan = json.load(file)
        if not isinstance(data_penyerahan, list):
            raise ValueError("Format file penyerahan tidak valid")

        for data in data_penyerahan:
            reservasi = self.reservasi_service.cari_reservasi(
                data["reservasi_id"]
            )
            if reservasi is None:
                raise ValueError("Reservasi penyerahan tidak ditemukan")

            list_equipment = []
            for detail in data.get("list_equipment", []):
                equipment = self.gudang_service.cari_equipment_id(
                    detail["equipment_id"]
                )
                if equipment is None:
                    raise ValueError("Equipment penyerahan tidak ditemukan")
                list_equipment.append(
                    DetailReservasi(equipment, detail["quantity"])
                )

            self.daftar_penyerahan.append(Penyerahan(
                data["penyerahan_id"],
                reservasi,
                datetime.fromisoformat(data["tanggal_penyerahan"]),
                list_equipment,
                data.get("status", "")
            ))

    def simpan_penyerahan(self):
        data_penyerahan = []
        for penyerahan in self.daftar_penyerahan:
            data_penyerahan.append({
                "penyerahan_id": penyerahan.penyerahan_id,
                "reservasi_id": penyerahan.reservasi.reservasi_id,
                "tanggal_penyerahan": (
                    penyerahan.tanggal_penyerahan.isoformat()
                ),
                "status": penyerahan.status,
                "list_equipment": [
                    {
                        "equipment_id": detail.equipment.equipment_id,
                        "quantity": detail.quantity
                    }
                    for detail in penyerahan.list_equipment
                ]
            })
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data_penyerahan, file, ensure_ascii=False, indent=2)

    def buat_penyerahan(self, penyerahan_id, reservasi, tanggal_penyerahan):
        reservasi_terdaftar = self.reservasi_service.cari_reservasi(
            reservasi.reservasi_id
        )
        if reservasi_terdaftar is None:
            raise ValueError("Reservasi tidak ditemukan")
        penyerahan = Penyerahan(
            penyerahan_id, reservasi_terdaftar, tanggal_penyerahan, []
        )
        self.daftar_penyerahan.append(penyerahan)
        self.simpan_penyerahan()
        return penyerahan

    def cari_penyerahan(self, penyerahan_id):
        for penyerahan in self.daftar_penyerahan:
            if penyerahan.penyerahan_id == penyerahan_id:
                return penyerahan
        return None

    def list_penyerahan(self, tampilkan=True):
        if tampilkan:
            for penyerahan in self.daftar_penyerahan:
                print(
                    f"{penyerahan.penyerahan_id} - "
                    f"{penyerahan.reservasi.reservasi_id} - "
                    f"{penyerahan.status}"
                )
        return self.daftar_penyerahan

    def tambah_detail(self, penyerahan_id, equipment, quantity):
        penyerahan = self.cari_penyerahan(penyerahan_id)
        if penyerahan is None:
            raise ValueError("Data tidak ditemukan")
        equipment_terdaftar = self.gudang_service.cari_equipment_id(
            equipment.equipment_id
        )
        if equipment_terdaftar is None:
            raise ValueError("Equipment tidak ditemukan di gudang")
        detail = penyerahan.tambah_equipment(
            equipment_terdaftar, quantity
        )
        self.simpan_penyerahan()
        return detail

    def ubah_status(self, penyerahan_id, status_baru):
        penyerahan = self.cari_penyerahan(penyerahan_id)
        if penyerahan is None:
            raise ValueError("Data tidak ditemukan")
        penyerahan.ubah_status(status_baru)
        self.simpan_penyerahan()
        return penyerahan