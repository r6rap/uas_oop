import csv
import os
from datetime import datetime
from models.event import Event
from models.penanggung_jawab import PenanggungJawab


class EventService:
    def __init__(self, file_path="event.txt"):
        self.file_path = file_path
        self.daftar_event = []
        self.muat_event()

    def muat_event(self):
        if not os.path.exists(self.file_path):
            return
        daftar_penanggung_jawab = {}
        with open(self.file_path, "r", newline="", encoding="utf-8") as file:
            pembaca = csv.DictReader(file, delimiter="|")
            for data in pembaca:
                nim = data["pj_nim"]
                if nim not in daftar_penanggung_jawab:
                    daftar_penanggung_jawab[nim] = PenanggungJawab(
                        nim, data["pj_nama"], data["pj_prodi"],
                        data["pj_fakultas"]
                    )
                penanggung_jawab = daftar_penanggung_jawab[nim]
                event = Event(
                    data["event_id"], data["nama"], data["deskripsi"],
                    data["prodi"], data["lokasi"],
                    datetime.fromisoformat(data["start_date"]),
                    datetime.fromisoformat(data["end_date"]),
                    penanggung_jawab, data["status"]
                )
                self.daftar_event.append(event)

    def simpan_event(self):
        kolom = [
            "event_id", "nama", "deskripsi", "prodi", "lokasi",
            "start_date", "end_date", "status", "pj_nim", "pj_nama",
            "pj_prodi", "pj_fakultas"
        ]
        with open(self.file_path, "w", newline="", encoding="utf-8") as file:
            penulis = csv.DictWriter(file, fieldnames=kolom, delimiter="|")
            penulis.writeheader()
            for event in self.daftar_event:
                penulis.writerow({
                    "event_id": event.event_id,
                    "nama": event.nama,
                    "deskripsi": event.deskripsi,
                    "prodi": event.prodi,
                    "lokasi": event.lokasi,
                    "start_date": event.start_date.isoformat(),
                    "end_date": event.end_date.isoformat(),
                    "status": event.status,
                    "pj_nim": event.penanggung_jawab.nim,
                    "pj_nama": event.penanggung_jawab.nama,
                    "pj_prodi": event.penanggung_jawab.prodi,
                    "pj_fakultas": event.penanggung_jawab.fakultas
                })

    def buat_event(self, event_id, nama, deskripsi, prodi, lokasi, start_date, end_date, penanggung_jawab):
        event = Event(event_id, nama, deskripsi, prodi, lokasi, start_date, end_date, penanggung_jawab)
        self.daftar_event.append(event)
        self.simpan_event()
        return event

    def cari_event(self, event_id):
        for event in self.daftar_event:
            if event.event_id == event_id:
                return event
        return None

    def update_event(self, event_id, nama=None, deskripsi=None, prodi=None, lokasi=None):
        event = self.cari_event(event_id)
        if event is None:
            raise ValueError("Data tidak ditemukan")
        event.update_event(nama, deskripsi, prodi, lokasi)
        self.simpan_event()
        return event

    def hapus_event(self, event_id):
        event = self.cari_event(event_id)
        if event is None:
            raise ValueError("Data tidak ditemukan")
        self.daftar_event.remove(event)
        event.hapus_event()
        self.simpan_event()

    def list_event(self, tampilkan=True):
        if tampilkan:
            for event in self.daftar_event:
                event.lihat_event()
        return self.daftar_event
