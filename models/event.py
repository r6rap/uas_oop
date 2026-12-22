class Event:
    status_event = ["Draft", "Scheduled", "Ongoing", "Completed", "Cancelled"]
    def __init__(self, event_id, nama, deskripsi, prodi, lokasi, start_date, end_date, bobot_prioritas=0, status="Draft"):
        self.event_id = event_id
        self.nama = nama
        self.deskripsi = deskripsi
        self.prodi = prodi
        self.lokasi = lokasi
        self.start_date = start_date
        self.end_date = end_date
        self.status = status
        self.bobot_prioritas = bobot_prioritas

    def ubah_status(self, new_status):
        if new_status not in self.status_event:
            raise ValueError("status tidak valid")
        self.status = new_status

    def validasi_tanggal(self):
        if self.start_date >= self.end_date:
            raise ValueError("tanggal mulai harus sebelum tanggal selesai")
        return True
