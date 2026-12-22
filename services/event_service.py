from models.event import Event
from utils.helper import validasi_tanggal


class EventService:
    def __init__(self):
        self.events = []
        self.next_id = 1

    def buat_event(self, nama, deskripsi, prodi, lokasi, start_date, end_date, bobot_prioritas=0):
        if isinstance(start_date, str):
            parsed_start = validasi_tanggal(start_date)
            if not parsed_start:
                raise ValueError("format tanggal mulai tidak valid (dd-mm-yyyy)")
            start_date = parsed_start
        if isinstance(end_date, str):
            parsed_end = validasi_tanggal(end_date)
            if not parsed_end:
                raise ValueError("Format tanggal selesai tidak valid (dd-mm-yyyy)")
            end_date = parsed_end

        event = Event(
            event_id=self.next_id,
            nama=nama,
            deskripsi=deskripsi,
            prodi=prodi,
            lokasi=lokasi,
            start_date=start_date,
            end_date=end_date,
            bobot_prioritas=bobot_prioritas,
            status="Draft",
        )

        event.validasi_tanggal()

        self.events.append(event)
        self.next_id += 1
        return event

    def get_by_id(self, event_id):
        for event in self.events:
            if event.event_id == event_id:
                return event
        return None

    def lihat_daftar_event(self, status=None, prodi=None):
        hasil = self.events
        if status:
            hasil = [e for e in hasil if e.status == status]
        if prodi:
            hasil = [e for e in hasil if e.prodi.lower() == prodi.lower()]
        return hasil

    def cari_event(self, keyword):
        keyword = keyword.lower()
        return [
            e for e in self.events
            if keyword in e.nama.lower() or keyword in e.deskripsi.lower()
        ]

    def update_event(
        self,
        event_id,
        nama=None,
        deskripsi=None,
        prodi=None,
        lokasi=None,
        start_date=None,
        end_date=None,
        bobot_prioritas=None,
    ):
        event = self.get_by_id(event_id)
        if not event:
            raise ValueError(f"event dengan ID {event_id} tidak ditemukan")

        if event.status != "Draft":
            raise ValueError("event tidak dapat diubah karena status bukan Draft")

        if nama is not None:
            event.nama = nama
        if deskripsi is not None:
            event.deskripsi = deskripsi
        if prodi is not None:
            event.prodi = prodi
        if lokasi is not None:
            event.lokasi = lokasi
        if bobot_prioritas is not None:
            event.bobot_prioritas = bobot_prioritas

        new_start = event.start_date
        new_end = event.end_date
        if start_date is not None:
            if isinstance(start_date, str):
                parsed_start = validasi_tanggal(start_date)
                if not parsed_start:
                    raise ValueError("format tanggal mulai tidak valid (dd-mm-yyyy)")
                new_start = parsed_start
            else:
                new_start = start_date
        if end_date is not None:
            if isinstance(end_date, str):
                parsed_end = validasi_tanggal(end_date)
                if not parsed_end:
                    raise ValueError("format tanggal selesai tidak valid (dd-mm-yyyy)")
                new_end = parsed_end
            else:
                new_end = end_date

        old_start, old_end = event.start_date, event.end_date
        event.start_date, event.end_date = new_start, new_end
        try:
            event.validasi_tanggal()
        except ValueError:
            event.start_date, event.end_date = old_start, old_end
            raise

        return event

    def ubah_status_event(self, event_id, new_status):
        event = self.get_by_id(event_id)
        if not event:
            raise ValueError(f"event dengan ID {event_id} tidak ditemukan")
        event.ubah_status(new_status)
        return event

    def batalkan_event(self, event_id):
        return self.ubah_status_event(event_id, "Cancelled")

    def hapus_event(self, event_id):
        event = self.get_by_id(event_id)
        if not event:
            raise ValueError(f"event dengan ID {event_id} tidak ditemukan")
        self.events.remove(event)
        return True
