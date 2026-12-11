import json
import os
from datetime import datetime
from models.event import Event
from models.penanggung_jawab import PenanggungJawab
from models.priority_queue import PriorityQueue
from models.reservasi import Reservasi


class ReservasiService:
    def __init__(self, gudang_service, event_service=None,
                 file_path="reservasi.json"):
        self.gudang_service = gudang_service
        self.event_service = event_service
        self.file_path = file_path
        self.daftar_reservasi = []
        self.antrean_prioritas = PriorityQueue()
        self.antrean_waitlist = PriorityQueue()
        self._sedang_kembalikan_stok = False
        self._sedang_proses_waitlist = False
        self.muat_reservasi()
        self._sinkronkan_antrean()
        if hasattr(self.gudang_service, "tambah_stok_listener"):
            self.gudang_service.tambah_stok_listener(self._on_stok_bertambah)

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
                data["status"],
                data.get("prioritas", "Sedang")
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
                "prioritas": reservasi.prioritas,
                "daftar_detail": data_detail
            })
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data_reservasi, file, ensure_ascii=False, indent=2)

    def buat_reservasi(self, reservasi_id, event, tanggal_reservasi,
                       prioritas="Sedang"):
        reservasi = Reservasi(
            reservasi_id, event, tanggal_reservasi, prioritas=prioritas
        )
        self.daftar_reservasi.append(reservasi)
        self._sinkronkan_antrean()
        self.simpan_reservasi()
        return reservasi

    def ubah_prioritas(self, reservasi_id, prioritas_baru):
        """Mengubah tingkat prioritas reservasi dan menyusun ulang antrean."""
        reservasi = self.cari_reservasi(reservasi_id)
        if reservasi is None:
            raise ValueError("Data tidak ditemukan")
        reservasi.ubah_prioritas(prioritas_baru)
        self._sinkronkan_antrean()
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

    def _on_stok_bertambah(self, _equipment, _jumlah):
        if not self._sedang_kembalikan_stok and not self._sedang_proses_waitlist:
            self.proses_waitlist()

    def _sinkronkan_satu_antrean(self, antrean, status_target):
        for item in antrean.to_list():
            if item.status != status_target:
                antrean.remove(item)
        for reservasi in self.daftar_reservasi:
            if reservasi.status == status_target and reservasi not in antrean:
                antrean.enqueue(reservasi)
        antrean.refresh()

    def _sinkronkan_antrean(self):
        self._sinkronkan_satu_antrean(self.antrean_prioritas, "Pending")
        self._sinkronkan_satu_antrean(self.antrean_waitlist, "Waitlisted")

    def _validasi_dan_cek_stok(self, reservasi, equipment_terblokir=None):
        gudang = self.gudang_service.gudang
        for detail in reservasi.daftar_detail:
            if detail.equipment.status != "Active":
                raise ValueError(
                    "Equipment tidak aktif dan tidak bisa direservasi"
                )
            if detail.equipment not in gudang.daftar_equipment:
                raise ValueError("Equipment tidak ditemukan di gudang")
        for detail in reservasi.daftar_detail:
            if equipment_terblokir and detail.equipment in equipment_terblokir:
                return False
            if gudang.daftar_equipment[detail.equipment] < detail.quantity:
                return False
        return True

    def _equipment_diblokir_waitlist(self, reservasi_target):
        kunci_target = reservasi_target.get_kunci_prioritas()
        terblokir = set()
        for tunggu in self.antrean_waitlist.to_list():
            if tunggu is reservasi_target:
                continue
            if tunggu.get_kunci_prioritas() <= kunci_target:
                for detail in tunggu.daftar_detail:
                    terblokir.add(detail.equipment)
        return terblokir

    def _ambil_antrean(self, antrean, tampilkan):
        self._sinkronkan_antrean()
        hasil = antrean.to_list()
        if tampilkan:
            for reservasi in hasil:
                nama_event = (
                    reservasi.event.nama
                    if reservasi.event is not None else "-"
                )
                mulai = (
                    reservasi.event.start_date.strftime("%d-%m-%Y")
                    if reservasi.event is not None else "-"
                )
                print(
                    f"{reservasi.reservasi_id} - {nama_event} "
                    f"[Prioritas: {reservasi.prioritas}] "
                    f"(Mulai: {mulai}) - {reservasi.status}"
                )
        return hasil

    def lihat_antrean_prioritas(self, tampilkan=True):
        """Mengembalikan daftar reservasi Pending terurut sesuai prioritas."""
        return self._ambil_antrean(self.antrean_prioritas, tampilkan)

    def lihat_waitlist(self, tampilkan=True):
        """Mengembalikan daftar reservasi Waitlisted terurut sesuai prioritas."""
        return self._ambil_antrean(self.antrean_waitlist, tampilkan)

    def reservasi_prioritas_teratas(self):
        """Melihat reservasi Pending dengan prioritas tertinggi tanpa menghapusnya."""
        self._sinkronkan_antrean()
        return self.antrean_prioritas.peek()

    def waitlist_teratas(self):
        """Melihat reservasi Waitlisted dengan prioritas tertinggi tanpa menghapusnya."""
        self._sinkronkan_antrean()
        return self.antrean_waitlist.peek()

    def ajukan_persetujuan(self, reservasi_id):
        """Menyetujui reservasi jika stok cukup, atau memasukkannya ke waitlist otomatis."""
        reservasi = self.cari_reservasi(reservasi_id)
        if reservasi is None:
            raise ValueError("Data tidak ditemukan")
        if reservasi.status == "Approved":
            return reservasi
        if reservasi.status in ("Cancelled", "Completed", "Rejected"):
            raise ValueError("Reservasi dengan status ini tidak dapat diproses")
        self._sinkronkan_antrean()
        terblokir = self._equipment_diblokir_waitlist(reservasi)
        if self._validasi_dan_cek_stok(reservasi, terblokir):
            return self.ubah_status(reservasi_id, "Approved")
        return self.ubah_status(reservasi_id, "Waitlisted")

    def proses_antrean_berikutnya(self):
        """Memproses reservasi Pending dengan prioritas tertinggi dari antrean."""
        self._sinkronkan_antrean()
        reservasi = self.antrean_prioritas.dequeue()
        return self.ajukan_persetujuan(reservasi.reservasi_id)

    def proses_semua_antrean(self):
        """Memproses seluruh reservasi Pending sesuai urutan prioritas."""
        self._sinkronkan_antrean()
        hasil = []
        while not self.antrean_prioritas.is_empty():
            hasil.append(self.proses_antrean_berikutnya())
        return hasil

    def proses_waitlist(self):
        """Mempromosikan reservasi Waitlisted menjadi Approved saat stok sudah mencukupi."""
        if self._sedang_proses_waitlist:
            return []
        self._sedang_proses_waitlist = True
        try:
            self._sinkronkan_antrean()
            kandidat = self.antrean_waitlist.to_list()
            gudang = self.gudang_service.gudang
            equipment_terblokir = set()
            dipromosikan = []
            for reservasi in kandidat:
                detail_valid = all(
                    detail.equipment.status == "Active"
                    and detail.equipment in gudang.daftar_equipment
                    for detail in reservasi.daftar_detail
                )
                if not detail_valid:
                    continue
                bisa_disetujui = all(
                    detail.equipment not in equipment_terblokir
                    and gudang.daftar_equipment[detail.equipment] >= detail.quantity
                    for detail in reservasi.daftar_detail
                )
                if bisa_disetujui:
                    for detail in reservasi.daftar_detail:
                        self.gudang_service.update_stok(
                            detail.equipment, -detail.quantity
                        )
                    reservasi.ubah_status("Approved")
                    dipromosikan.append(reservasi)
                else:
                    for detail in reservasi.daftar_detail:
                        equipment_terblokir.add(detail.equipment)
            if dipromosikan:
                self._sinkronkan_antrean()
                self.simpan_reservasi()
            return dipromosikan
        finally:
            self._sedang_proses_waitlist = False

    def ubah_status(self, reservasi_id, status_baru):
        reservasi = self.cari_reservasi(reservasi_id)
        if reservasi is None:
            raise ValueError("Data tidak ditemukan")
        status_lama = reservasi.status
        if status_baru == "Approved" and status_lama != "Approved":
            if not self._validasi_dan_cek_stok(reservasi):
                raise ValueError("Stok tidak cukup")
            for detail in reservasi.daftar_detail:
                self.gudang_service.update_stok(
                    detail.equipment, -detail.quantity
                )
        stok_dikembalikan = (
            status_lama == "Approved"
            and status_baru in ("Cancelled", "Completed")
        )
        if stok_dikembalikan:
            self._sedang_kembalikan_stok = True
            try:
                for detail in reservasi.daftar_detail:
                    self.gudang_service.update_stok(
                        detail.equipment, detail.quantity
                    )
            finally:
                self._sedang_kembalikan_stok = False
        reservasi.ubah_status(status_baru)
        self._sinkronkan_antrean()
        if stok_dikembalikan or (
            status_lama == "Waitlisted"
            and status_baru in ("Cancelled", "Rejected")
        ):
            self.proses_waitlist()
        self.simpan_reservasi()
        return reservasi

    def batalkan_reservasi(self, reservasi_id):
        return self.ubah_status(reservasi_id, "Cancelled")
