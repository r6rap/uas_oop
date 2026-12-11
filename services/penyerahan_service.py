import json
import os
from datetime import datetime
from models.detail_reservasi import DetailReservasi
from models.penyerahan import Penyerahan
from models.priority_queue import PriorityQueue


class PenyerahanService:
    STATUS_SELESAI = ("Delivered", "Completed", "Cancelled", "Rejected")

    def __init__(
        self, gudang_service, reservasi_service,
        file_path="penyerahan.json"
    ):
        self.gudang_service = gudang_service
        self.reservasi_service = reservasi_service
        self.file_path = file_path
        self.daftar_penyerahan = []
        self.antrean_penyerahan = PriorityQueue()
        self.muat_penyerahan()
        self._sinkronkan_antrean()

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
                data.get("status", ""),
                data.get("prioritas")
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
                "prioritas": penyerahan.prioritas,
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

    def _sinkronkan_antrean(self):
        for item in self.antrean_penyerahan.to_list():
            if item.status in self.STATUS_SELESAI:
                self.antrean_penyerahan.remove(item)
        for penyerahan in self.daftar_penyerahan:
            if (
                penyerahan.status not in self.STATUS_SELESAI
                and penyerahan not in self.antrean_penyerahan
            ):
                self.antrean_penyerahan.enqueue(penyerahan)
        self.antrean_penyerahan.refresh()

    def buat_penyerahan(
        self, penyerahan_id, reservasi, tanggal_penyerahan, prioritas=None
    ):
        reservasi_terdaftar = self.reservasi_service.cari_reservasi(
            reservasi.reservasi_id
        )
        if reservasi_terdaftar is None:
            raise ValueError("Reservasi tidak ditemukan")
        penyerahan = Penyerahan(
            penyerahan_id, reservasi_terdaftar, tanggal_penyerahan, [],
            prioritas=prioritas
        )
        self.daftar_penyerahan.append(penyerahan)
        self._sinkronkan_antrean()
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
        self._sinkronkan_antrean()
        self.simpan_penyerahan()
        return penyerahan

    def ubah_prioritas(self, penyerahan_id, prioritas_baru):
        """Mengubah prioritas penyerahan dan memperbarui antrean prioritas."""
        penyerahan = self.cari_penyerahan(penyerahan_id)
        if penyerahan is None:
            raise ValueError("Data tidak ditemukan")
        penyerahan.ubah_prioritas(prioritas_baru)
        self._sinkronkan_antrean()
        self.simpan_penyerahan()
        return penyerahan

    def lihat_antrean_penyerahan(self, tampilkan=True):
        """Mengembalikan daftar penyerahan yang belum selesai terurut sesuai prioritas."""
        self._sinkronkan_antrean()
        hasil = self.antrean_penyerahan.to_list()
        if tampilkan:
            for penyerahan in hasil:
                nama_event = (
                    penyerahan.reservasi.event.nama
                    if penyerahan.reservasi is not None
                    and penyerahan.reservasi.event is not None
                    else "-"
                )
                print(
                    f"{penyerahan.penyerahan_id} - {penyerahan.reservasi.reservasi_id} "
                    f"({nama_event}) [Prioritas: {penyerahan.prioritas}] - "
                    f"{penyerahan.status or 'Menunggu'}"
                )
        return hasil

    def penyerahan_prioritas_teratas(self):
        """Melihat penyerahan prioritas tertinggi tanpa menghapusnya dari antrean."""
        self._sinkronkan_antrean()
        return self.antrean_penyerahan.peek()

    def proses_penyerahan_berikutnya(self, status_baru="Delivered"):
        """Memproses penyerahan dengan prioritas tertinggi dari antrean."""
        self._sinkronkan_antrean()
        if self.antrean_penyerahan.is_empty():
            raise ValueError("Antrean penyerahan kosong")
        penyerahan = self.antrean_penyerahan.dequeue()
        return self.ubah_status(penyerahan.penyerahan_id, status_baru)