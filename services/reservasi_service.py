import json
import os
from datetime import datetime
from models.event import Event
from models.penanggung_jawab import PenanggungJawab
from models.reservasi import Reservasi


class ReservasiService:
    def __init__(self, gudang_service, event_service=None,
                 file_path="reservasi.json"):
        self.gudang_service = gudang_service
        self.event_service = event_service
        self.file_path = file_path
        self.daftar_reservasi = []
        self.muat_reservasi()

    def muat_reservasi(self):
        if not os.path.exists(self.file_path):
            return
        with open(self.file_path, "r", encoding="utf-8") as file:
            data_reservasi = json.load(file)
        if not isinstance(data_reservasi, list):
            raise ValueError("Format file reservasi tidak valid")
        if len(data_reservasi) > 0 and self.event_service is None:
            raise ValueError("EventService diperlukan untuk memuat reservasi")
        for data in data_reservasi:
            event = self.event_service.cari_event(data["event_id"])
            if event is None:
                data_event = data["event"]
                data_penanggung_jawab = data_event["penanggung_jawab"]
                penanggung_jawab = PenanggungJawab(
                    data_penanggung_jawab["nim"],
                    data_penanggung_jawab["nama"],
                    data_penanggung_jawab["prodi"],
                    data_penanggung_jawab["fakultas"]
                )
                event = Event(
                    data_event["event_id"], data_event["nama"],
                    data_event["deskripsi"], data_event["prodi"],
                    data_event["lokasi"],
                    datetime.fromisoformat(data_event["start_date"]),
                    datetime.fromisoformat(data_event["end_date"]),
                    penanggung_jawab, data_event["status"]
                )
            reservasi = Reservasi(
                data["reservasi_id"], event,
                datetime.fromisoformat(data["tanggal_reservasi"]),
                data["status"]
            )
            for detail in data["daftar_detail"]:
                equipment = self.gudang_service.cari_equipment_id(
                    detail["equipment_id"]
                )
                if equipment is None:
                    raise ValueError("Equipment reservasi tidak ditemukan")
                status_equipment = equipment.status
                equipment.status = "Active"
                try:
                    reservasi.tambah_equipment(equipment, detail["quantity"])
                finally:
                    equipment.status = status_equipment
            self.daftar_reservasi.append(reservasi)

    def simpan_reservasi(self):
        data_reservasi = []
        for reservasi in self.daftar_reservasi:
            data_detail = []
            for detail in reservasi.daftar_detail:
                data_detail.append({
                    "equipment_id": detail.equipment.equipment_id,
                    "quantity": detail.quantity
                })
            event = reservasi.event
            data_reservasi.append({
                "reservasi_id": reservasi.reservasi_id,
                "event_id": reservasi.event.event_id,
                "event": {
                    "event_id": event.event_id,
                    "nama": event.nama,
                    "deskripsi": event.deskripsi,
                    "prodi": event.prodi,
                    "lokasi": event.lokasi,
                    "start_date": event.start_date.isoformat(),
                    "end_date": event.end_date.isoformat(),
                    "status": event.status,
                    "penanggung_jawab": {
                        "nim": event.penanggung_jawab.nim,
                        "nama": event.penanggung_jawab.nama,
                        "prodi": event.penanggung_jawab.prodi,
                        "fakultas": event.penanggung_jawab.fakultas
                    }
                },
                "tanggal_reservasi": reservasi.tanggal_reservasi.isoformat(),
                "status": reservasi.status,
                "daftar_detail": data_detail
            })
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data_reservasi, file, ensure_ascii=False, indent=2)

    def buat_reservasi(self, reservasi_id, event, tanggal_reservasi):
        reservasi = Reservasi(reservasi_id, event, tanggal_reservasi)
        self.daftar_reservasi.append(reservasi)
        self.simpan_reservasi()
        return reservasi

    def cari_reservasi(self, reservasi_id):
        for reservasi in self.daftar_reservasi:
            if reservasi.reservasi_id == reservasi_id:
                return reservasi
        return None

    def list_reservasi(self, tampilkan=True):
        if tampilkan:
            for reservasi in self.daftar_reservasi:
                print(f"{reservasi.reservasi_id} - {reservasi.event.nama} - {reservasi.status}")
        return self.daftar_reservasi

    def cari_reservasi_event(self, event):
        hasil = []
        for reservasi in self.daftar_reservasi:
            if reservasi.event == event:
                hasil.append(reservasi)
        return hasil

    def tambah_detail(self, reservasi_id, equipment, quantity):
        reservasi = self.cari_reservasi(reservasi_id)
        if reservasi is None:
            raise ValueError("Data tidak ditemukan")
        detail = reservasi.tambah_equipment(equipment, quantity)
        self.simpan_reservasi()
        return detail

    def ubah_status(self, reservasi_id, status_baru):
        reservasi = self.cari_reservasi(reservasi_id)
        if reservasi is None:
            raise ValueError("Data tidak ditemukan")
        status_lama = reservasi.status
        gudang = self.gudang_service.gudang
        if status_baru == "Approved" and status_lama != "Approved":
            for detail in reservasi.daftar_detail:
                if detail.equipment.status != "Active":
                    raise ValueError("Equipment tidak aktif dan tidak bisa direservasi")
                if detail.equipment not in gudang.daftar_equipment:
                    raise ValueError("Equipment tidak ditemukan di gudang")
                if gudang.daftar_equipment[detail.equipment] < detail.quantity:
                    raise ValueError("Stok tidak cukup")
            for detail in reservasi.daftar_detail:
                self.gudang_service.update_stok(
                    detail.equipment, -detail.quantity
                )
        if (status_lama == "Approved" and
                (status_baru == "Cancelled" or
                 status_baru == "Completed")):
            for detail in reservasi.daftar_detail:
                self.gudang_service.update_stok(
                    detail.equipment, detail.quantity
                )
        reservasi.ubah_status(status_baru)
        self.simpan_reservasi()
        return reservasi

    def batalkan_reservasi(self, reservasi_id):
        return self.ubah_status(reservasi_id, "Cancelled")
