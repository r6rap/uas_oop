from datetime import datetime
import sys
from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment
from models.gudang import Gudang
from models.penanggung_jawab import PenanggungJawab
from services.event_service import EventService
from services.gudang_service import GudangService
from services.penyerahan_service import PenyerahanService
from services.reservasi_service import ReservasiService
from utils.helper import cetak_judul, generate_id, input_angka, validasi_tanggal


def input_tanggal(pesan):
    while True:
        tanggal = validasi_tanggal(input(pesan))
        if tanggal is not None:
            return tanggal
        print("Format tanggal harus dd-mm-yyyy")

def kelola_event(event_service, penanggung_jawab, nomor_event):
    while True:
        cetak_judul("Kelola Event")
        print("1. Buat event")
        print("2. Lihat event")
        print("3. Ubah event")
        print("4. Hapus event")
        print("0. Kembali")
        pilihan = input_angka("Pilih menu: ")
        if pilihan == 0:
            return nomor_event, penanggung_jawab
        if pilihan == 1:
            if penanggung_jawab is None:
                nim = input("NIM penanggung jawab: ")
                nama_pj = input("Nama penanggung jawab: ")
                prodi_pj = input("Prodi penanggung jawab: ")
                fakultas_pj = input("Fakultas penanggung jawab: ")
                penanggung_jawab = PenanggungJawab(
                    nim, nama_pj, prodi_pj, fakultas_pj
                )
            nama = input("Nama event: ")
            deskripsi = input("Deskripsi: ")
            prodi = input("Prodi: ")
            lokasi = input("Lokasi: ")
            start_date = input_tanggal("Tanggal mulai dd-mm-yyyy: ")
            end_date = input_tanggal("Tanggal selesai dd-mm-yyyy: ")
            try:
                event_id = generate_id("EVT", nomor_event)
                while event_service.cari_event(event_id) is not None:
                    nomor_event += 1
                    event_id = generate_id("EVT", nomor_event)
                event_service.buat_event(
                    event_id, nama, deskripsi, prodi, lokasi, start_date,
                    end_date, penanggung_jawab
                )
                nomor_event += 1
                print("Event berhasil dibuat")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 2:
            daftar_event = event_service.list_event()
            if len(daftar_event) == 0:
                print("Data tidak ditemukan")
        elif pilihan == 3:
            event_id = input("ID event: ")
            nama = input("Nama baru, kosongkan jika tetap: ")
            deskripsi = input("Deskripsi baru, kosongkan jika tetap: ")
            prodi = input("Prodi baru, kosongkan jika tetap: ")
            lokasi = input("Lokasi baru, kosongkan jika tetap: ")
            try:
                event_service.update_event(
                    event_id, nama or None, deskripsi or None,
                    prodi or None, lokasi or None
                )
                print("Event berhasil diubah")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 4:
            try:
                event_service.hapus_event(input("ID event: "))
                print("Event berhasil dihapus")
            except ValueError as kesalahan:
                print(kesalahan)
        else:
            print("Pilihan tidak tersedia")


def kelola_gudang(gudang_service, nomor_equipment):
    while True:
        cetak_judul("Kelola Gudang")
        print("1. Tambah equipment")
        print("2. Lihat equipment")
        print("3. Cari equipment")
        print("4. Ubah stok")
        print("0. Kembali")
        pilihan = input_angka("Pilih menu: ")
        if pilihan == 0:
            return nomor_equipment
        if pilihan == 1:
            nama = input("Nama equipment: ")
            deskripsi = input("Deskripsi: ")
            print("1. Umum")
            print("2. Audio")
            print("3. Visual")
            print("4. Furniture")
            kategori = input_angka("Pilih kategori: ")
            equipment_id = generate_id("EQP", nomor_equipment)
            while gudang_service.cari_equipment_id(equipment_id) is not None:
                nomor_equipment += 1
                equipment_id = generate_id("EQP", nomor_equipment)
            if kategori == 2:
                equipment = AudioEquipment(
                    equipment_id, nama, deskripsi, input("Tipe perangkat: ")
                )
            elif kategori == 3:
                equipment = VisualEquipment(
                    equipment_id, nama, deskripsi, input("Ukuran layar: ")
                )
            elif kategori == 4:
                equipment = Furniture(
                    equipment_id, nama, deskripsi, input("Material: ")
                )
            elif kategori == 1:
                equipment = Equipment(equipment_id, nama, deskripsi)
            else:
                print("Pilihan tidak tersedia")
                continue
            stok = input_angka("Stok awal: ")
            try:
                gudang_service.tambah_equipment(equipment, stok)
                nomor_equipment += 1
                print("Equipment berhasil ditambahkan")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 2:
            daftar = gudang_service.list_equipment()
            if len(daftar) == 0:
                print("Data tidak ditemukan")
        elif pilihan == 3:
            hasil = gudang_service.cari_equipment(input("Kata kunci: "))
            for equipment in hasil:
                print(equipment.get_detail())
        elif pilihan == 4:
            hasil = gudang_service.cari_equipment(input("Nama equipment: "))
            if len(hasil) == 0:
                print("Data tidak ditemukan")
            else:
                for i, equipment in enumerate(hasil):
                    print(f"{i + 1}. {equipment.equipment_id} - {equipment.nama}")
                nomor = input_angka("Pilih equipment: ")
                if nomor < 1 or nomor > len(hasil):
                    print("Pilihan tidak tersedia")
                else:
                    jumlah = input_angka("Jumlah perubahan stok: ")
                    try:
                        gudang_service.update_stok(hasil[nomor - 1], jumlah)
                        print("Stok berhasil diubah")
                    except ValueError as kesalahan:
                        print(kesalahan)
        else:
            print("Pilihan tidak tersedia")


def pilih_event(event_service):
    daftar_event = event_service.list_event()
    if len(daftar_event) == 0:
        print("Data tidak ditemukan")
        return None
    for event in daftar_event:
        print(f"{event.event_id} - {event.nama}")
    event_id = input("ID event: ")
    event = event_service.cari_event(event_id)
    if event is None:
        print("Data tidak ditemukan")
    return event


def pilih_equipment(gudang_service):
    equipment_list = gudang_service.list_equipment()
    if len(equipment_list) == 0:
        print("Data tidak ditemukan")
        return None
    kata_kunci = input("Kata kunci nama equipment: ")
    hasil = gudang_service.cari_equipment(kata_kunci)
    if len(hasil) == 0:
        print("Data tidak ditemukan")
        return None
    for i, equipment in enumerate(hasil):
        print(f"{i + 1}. {equipment.equipment_id} - {equipment.nama}")
    nomor = input_angka("Pilih equipment: ")
    if nomor < 1 or nomor > len(hasil):
        print("Pilihan tidak tersedia")
        return None
    return hasil[nomor - 1]


def kelola_reservasi(reservasi_service, event_service, gudang_service,
                     nomor_reservasi):
    while True:
        cetak_judul("Kelola Reservasi")
        print("1. Buat reservasi")
        print("2. Lihat reservasi")
        print("3. Tambah equipment")
        print("4. Setujui reservasi")
        print("5. Batalkan reservasi")
        print("6. Tandai selesai")
        print("7. Lihat antrean prioritas")
        print("8. Lihat waitlist")
        print("9. Proses antrean prioritas berikutnya")
        print("10. Proses semua antrean prioritas")
        print("11. Ajukan persetujuan (auto waitlist)")
        print("12. Proses waitlist")
        print("13. Ubah prioritas reservasi")
        print("0. Kembali")
        pilihan = input_angka("Pilih menu: ")
        if pilihan == 0:
            return nomor_reservasi
        if pilihan == 1:
            event = pilih_event(event_service)
            if event is not None:
                prioritas = (
                    input("Prioritas (Tinggi/Sedang/Rendah, kosongkan=Sedang): ").strip()
                    or "Sedang"
                )
                reservasi_id = generate_id("RSV", nomor_reservasi)
                while reservasi_service.cari_reservasi(reservasi_id) is not None:
                    nomor_reservasi += 1
                    reservasi_id = generate_id("RSV", nomor_reservasi)
                try:
                    reservasi_service.buat_reservasi(
                        reservasi_id, event, datetime.now(), prioritas=prioritas
                    )
                    nomor_reservasi += 1
                    print(
                        f"Reservasi berhasil dibuat dengan ID {reservasi_id} "
                        f"(Prioritas: {prioritas})"
                    )
                except ValueError as kesalahan:
                    print(kesalahan)
        elif pilihan == 2:
            daftar = reservasi_service.list_reservasi()
            if len(daftar) == 0:
                print("Data tidak ditemukan")
        elif pilihan == 3:
            reservasi_id = input("ID reservasi: ")
            equipment = pilih_equipment(gudang_service)
            if equipment is None:
                continue
            quantity = input_angka("Quantity: ")
            try:
                reservasi_service.tambah_detail(
                    reservasi_id, equipment, quantity
                )
                print("Equipment berhasil ditambahkan")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 4:
            try:
                reservasi_service.ubah_status(
                    input("ID reservasi: "), "Approved"
                )
                print("Reservasi berhasil disetujui")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 5:
            try:
                reservasi_service.batalkan_reservasi(input("ID reservasi: "))
                print("Reservasi berhasil dibatalkan")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 6:
            try:
                reservasi_service.ubah_status(
                    input("ID reservasi: "), "Completed"
                )
                print("Reservasi ditandai selesai")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 7:
            daftar = reservasi_service.lihat_antrean_prioritas()
            if len(daftar) == 0:
                print("Antrean prioritas kosong")
        elif pilihan == 8:
            daftar = reservasi_service.lihat_waitlist()
            if len(daftar) == 0:
                print("Waitlist kosong")
        elif pilihan == 9:
            try:
                reservasi = reservasi_service.proses_antrean_berikutnya()
                print(
                    f"Reservasi {reservasi.reservasi_id} diproses "
                    f"dengan status {reservasi.status}"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 10:
            try:
                hasil = reservasi_service.proses_semua_antrean()
                if len(hasil) == 0:
                    print("Antrean prioritas kosong")
                else:
                    for reservasi in hasil:
                        print(
                            f"{reservasi.reservasi_id} - "
                            f"{reservasi.event.nama} -> {reservasi.status}"
                        )
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 11:
            try:
                reservasi = reservasi_service.ajukan_persetujuan(
                    input("ID reservasi: ")
                )
                print(
                    f"Reservasi {reservasi.reservasi_id} berstatus "
                    f"{reservasi.status}"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 12:
            dipromosikan = reservasi_service.proses_waitlist()
            if len(dipromosikan) == 0:
                print("Tidak ada waitlist yang dapat dipromosikan")
            else:
                for reservasi in dipromosikan:
                    print(
                        f"Waitlist dipromosikan: {reservasi.reservasi_id} - "
                        f"{reservasi.event.nama} -> {reservasi.status}"
                    )
        elif pilihan == 13:
            try:
                reservasi = reservasi_service.ubah_prioritas(
                    input("ID reservasi: "),
                    input("Prioritas baru (Tinggi/Sedang/Rendah): ")
                )
                print(
                    f"Prioritas {reservasi.reservasi_id} diubah menjadi "
                    f"{reservasi.prioritas}"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        else:
            print("Pilihan tidak tersedia")


def kelola_penyerahan(penyerahan_service, reservasi_service, gudang_service,
                      nomor_penyerahan):
    while True:
        cetak_judul("Kelola Penyerahan")
        print("1. Buat penyerahan")
        print("2. Lihat penyerahan")
        print("3. Tambah equipment penyerahan")
        print("4. Lihat antrean prioritas penyerahan")
        print("5. Proses penyerahan prioritas teratas")
        print("6. Ubah prioritas penyerahan")
        print("7. Ubah status penyerahan")
        print("0. Kembali")
        pilihan = input_angka("Pilih menu: ")
        if pilihan == 0:
            return nomor_penyerahan
        if pilihan == 1:
            daftar_reservasi = reservasi_service.list_reservasi()
            if len(daftar_reservasi) == 0:
                print("Data reservasi kosong")
                continue
            reservasi = reservasi_service.cari_reservasi(input("ID reservasi: "))
            if reservasi is None:
                print("Data tidak ditemukan")
                continue
            prioritas_input = input(
                "Prioritas (Tinggi/Sedang/Rendah, kosongkan=ikuti reservasi): "
            ).strip()
            prioritas = prioritas_input or None
            penyerahan_id = generate_id("PNY", nomor_penyerahan)
            while penyerahan_service.cari_penyerahan(penyerahan_id) is not None:
                nomor_penyerahan += 1
                penyerahan_id = generate_id("PNY", nomor_penyerahan)
            try:
                penyerahan = penyerahan_service.buat_penyerahan(
                    penyerahan_id, reservasi, datetime.now(), prioritas=prioritas
                )
                nomor_penyerahan += 1
                print(
                    f"Penyerahan berhasil dibuat dengan ID {penyerahan_id} "
                    f"(Prioritas: {penyerahan.prioritas})"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 2:
            daftar = penyerahan_service.list_penyerahan()
            if len(daftar) == 0:
                print("Data tidak ditemukan")
        elif pilihan == 3:
            penyerahan_id = input("ID penyerahan: ")
            equipment = pilih_equipment(gudang_service)
            if equipment is None:
                continue
            quantity = input_angka("Quantity: ")
            try:
                penyerahan_service.tambah_detail(
                    penyerahan_id, equipment, quantity
                )
                print("Equipment penyerahan berhasil ditambahkan")
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 4:
            daftar = penyerahan_service.lihat_antrean_penyerahan()
            if len(daftar) == 0:
                print("Antrean penyerahan kosong")
        elif pilihan == 5:
            try:
                penyerahan = penyerahan_service.proses_penyerahan_berikutnya()
                print(
                    f"Penyerahan {penyerahan.penyerahan_id} diproses "
                    f"dengan status {penyerahan.status}"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 6:
            try:
                penyerahan = penyerahan_service.ubah_prioritas(
                    input("ID penyerahan: "),
                    input("Prioritas baru (Tinggi/Sedang/Rendah): ")
                )
                print(
                    f"Prioritas {penyerahan.penyerahan_id} diubah menjadi "
                    f"{penyerahan.prioritas}"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        elif pilihan == 7:
            try:
                penyerahan = penyerahan_service.ubah_status(
                    input("ID penyerahan: "),
                    input("Status baru (Delivered/Completed/Cancelled): ")
                )
                print(
                    f"Status {penyerahan.penyerahan_id} diubah menjadi "
                    f"{penyerahan.status}"
                )
            except ValueError as kesalahan:
                print(kesalahan)
        else:
            print("Pilihan tidak tersedia")


def main():
    cetak_judul("Event and Equipment Management")
    penanggung_jawab = None
    event_service = EventService()
    gudang = Gudang("GDG-001", "Gudang Utama")
    gudang_service = GudangService(gudang)
    reservasi_service = ReservasiService(gudang_service, event_service)
    penyerahan_service = PenyerahanService(gudang_service, reservasi_service)
    nomor_event = 1
    nomor_reservasi = 1
    nomor_equipment = 1
    nomor_penyerahan = 1
    while True:
        cetak_judul("Menu Utama")
        print("1. Tambah atau kelola event")
        print("2. Kelola reservasi")
        print("3. Tambah atau kelola equipment")
        print("4. Kelola penyerahan")
        print("0. Keluar")
        pilihan = input_angka("Pilih menu: ")
        if pilihan == 1:
            nomor_event, penanggung_jawab = kelola_event(
                event_service, penanggung_jawab, nomor_event
            )
        elif pilihan == 2:
            nomor_reservasi = kelola_reservasi(
                reservasi_service, event_service, gudang_service,
                nomor_reservasi
            )
        elif pilihan == 3:
            nomor_equipment = kelola_gudang(gudang_service, nomor_equipment)
        elif pilihan == 4:
            nomor_penyerahan = kelola_penyerahan(
                penyerahan_service, reservasi_service, gudang_service,
                nomor_penyerahan
            )
        elif pilihan == 0:
            print("Program selesai")
            break
        else:
            print("Pilihan tidak tersedia")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        main()
    else:
        from gui import jalankan_gui
        jalankan_gui()
