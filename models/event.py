from datetime import datetime

class Event:
    status_tersedia = ["Draft", "Scheduled", "Ongoing", "Completed", "Cancelled"]

    def __init__(self, event_id, nama, deskripsi, prodi, lokasi, start_date, end_date, penanggung_jawab, status="Draft"):
        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            raise ValueError("Tanggal harus bertipe datetime")
        if end_date < start_date:
            raise ValueError("Tanggal selesai tidak boleh sebelum tanggal mulai")
        self.event_id = event_id
        self.nama = nama
        self.deskripsi = deskripsi
        self.prodi = prodi
        self.lokasi = lokasi
        self.start_date = start_date
        self.end_date = end_date
        self.status = status
        self.penanggung_jawab = penanggung_jawab

    def reschedule(self, start_date_baru, end_date_baru):
        if self.status == "Completed" or self.status == "Cancelled":
            raise ValueError("Event yang selesai atau dibatalkan tidak bisa diubah")
        if not isinstance(start_date_baru, datetime) or not isinstance(end_date_baru, datetime):
            raise ValueError("Tanggal harus bertipe datetime")
        if end_date_baru < start_date_baru:
            raise ValueError("Tanggal selesai tidak boleh sebelum tanggal mulai")
        self.start_date = start_date_baru
        self.end_date = end_date_baru

    def ubah_status(self, status_baru):
        self.status = status_baru

    def update_event(self, nama=None, deskripsi=None, prodi=None, lokasi=None):
        if nama is not None:
            self.nama = nama
        if deskripsi is not None:
            self.deskripsi = deskripsi
        if prodi is not None:
            self.prodi = prodi
        if lokasi is not None:
            self.lokasi = lokasi

    def hapus_event(self):
        self.status = "Cancelled"

    def lihat_event(self):
        print(f"ID: {self.event_id}")
        print(f"Nama: {self.nama}")
        print(f"Deskripsi: {self.deskripsi}")
        print(f"Prodi: {self.prodi}")
        print(f"Lokasi: {self.lokasi}")
        print(f"Tanggal: {self.start_date} sampai {self.end_date}")
        print(f"Status: {self.status}")
        print(f"Penanggung jawab: {self.penanggung_jawab.nama}")
    