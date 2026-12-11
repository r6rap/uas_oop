from datetime import datetime
from tkinter import messagebox
import customtkinter as ctk
from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment
from models.gudang import Gudang
from models.penanggung_jawab import PenanggungJawab
from models.priority_queue import PRIORITAS_TERSEDIA
from services.event_service import EventService
from services.gudang_service import GudangService
from services.penyerahan_service import PenyerahanService
from services.reservasi_service import ReservasiService
from utils.helper import generate_id, validasi_tanggal


class AplikasiEventEquipment(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Event and Equipment Management")
        self.geometry("1100x760")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.event_service = EventService()
        gudang = Gudang("GDG-001", "Gudang Utama")
        self.gudang_service = GudangService(gudang)
        self.reservasi_service = ReservasiService(
            self.gudang_service, self.event_service
        )
        self.penyerahan_service = PenyerahanService(
            self.gudang_service, self.reservasi_service
        )

        judul = ctk.CTkLabel(
            self, text="Event and Equipment Management",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        judul.pack(pady=(18, 8))

        self.tab = ctk.CTkTabview(self)
        self.tab.pack(fill="both", expand=True, padx=18, pady=12)
        self.tab_event = self.tab.add("Event")
        self.tab_equipment = self.tab.add("Equipment")
        self.tab_reservasi = self.tab.add("Reservasi")
        self.tab_antrean = self.tab.add("Antrean Prioritas")
        self.tab_penyerahan = self.tab.add("Penyerahan")

        self.buat_tab_event()
        self.buat_tab_equipment()
        self.buat_tab_reservasi()
        self.buat_tab_antrean()
        self.buat_tab_penyerahan()
        self.perbarui_semua()

    def buat_field(self, parent, teks, baris, kolom):
        label = ctk.CTkLabel(parent, text=teks)
        label.grid(row=baris * 2, column=kolom, sticky="w", padx=8, pady=(6, 0))
        masukan = ctk.CTkEntry(parent, width=220)
        masukan.grid(
            row=baris * 2 + 1, column=kolom, sticky="ew",
            padx=8, pady=(0, 5)
        )
        return masukan

    def buat_kotak_teks(self, parent):
        kotak = ctk.CTkTextbox(parent, width=500, height=490)
        kotak.pack(fill="both", expand=True, padx=8, pady=8)
        kotak.configure(state="disabled")
        return kotak

    def isi_kotak_teks(self, kotak, teks):
        kotak.configure(state="normal")
        kotak.delete("1.0", "end")
        kotak.insert("1.0", teks)
        kotak.configure(state="disabled")

    def buat_tab_event(self):
        self.tab_event.grid_columnconfigure(0, weight=1)
        self.tab_event.grid_columnconfigure(1, weight=1)
        form = ctk.CTkFrame(self.tab_event)
        form.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            form, text="Tambah event",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=2, pady=8)

        self.nim_pj = self.buat_field(form, "NIM penanggung jawab", 1, 0)
        self.nama_pj = self.buat_field(form, "Nama penanggung jawab", 1, 1)
        self.prodi_pj = self.buat_field(form, "Prodi penanggung jawab", 2, 0)
        self.fakultas_pj = self.buat_field(form, "Fakultas penanggung jawab", 2, 1)
        self.nama_event = self.buat_field(form, "Nama event", 3, 0)
        self.prodi_event = self.buat_field(form, "Prodi event", 3, 1)
        self.lokasi_event = self.buat_field(form, "Lokasi", 4, 0)
        self.mulai_event = self.buat_field(form, "Tanggal mulai dd-mm-yyyy", 4, 1)
        self.selesai_event = self.buat_field(form, "Tanggal selesai dd-mm-yyyy", 5, 0)
        self.deskripsi_event = self.buat_field(form, "Deskripsi", 5, 1)

        tombol_tambah = ctk.CTkButton(
            form, text="Simpan event", command=self.buat_event
        )
        tombol_tambah.grid(
            row=12, column=0, columnspan=2, padx=8, pady=12, sticky="ew"
        )

        daftar = ctk.CTkFrame(self.tab_event)
        daftar.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            daftar, text="Daftar event",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(8, 2))
        self.event_terpilih = ctk.CTkComboBox(daftar, values=[""])
        self.event_terpilih.pack(fill="x", padx=8, pady=6)
        tombol = ctk.CTkFrame(daftar, fg_color="transparent")
        tombol.pack(fill="x", padx=8)
        ctk.CTkButton(
            tombol, text="Muat ulang", command=self.perbarui_event
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(
            tombol, text="Hapus event", command=self.hapus_event
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))
        self.kotak_event = self.buat_kotak_teks(daftar)

    def buat_tab_equipment(self):
        self.tab_equipment.grid_columnconfigure(0, weight=1)
        self.tab_equipment.grid_columnconfigure(1, weight=1)
        form = ctk.CTkFrame(self.tab_equipment)
        form.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            form, text="Tambah equipment",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(10, 4))
        self.nama_equipment = ctk.CTkEntry(form, placeholder_text="Nama")
        self.nama_equipment.pack(fill="x", padx=10, pady=5)
        self.deskripsi_equipment = ctk.CTkEntry(
            form, placeholder_text="Deskripsi"
        )
        self.deskripsi_equipment.pack(fill="x", padx=10, pady=5)
        self.kategori_equipment = ctk.CTkComboBox(
            form, values=["Umum", "Audio", "Visual", "Furniture"]
        )
        self.kategori_equipment.set("Umum")
        self.kategori_equipment.pack(fill="x", padx=10, pady=5)
        self.detail_equipment = ctk.CTkEntry(
            form, placeholder_text="Tipe perangkat, ukuran layar, atau material"
        )
        self.detail_equipment.pack(fill="x", padx=10, pady=5)
        self.stok_awal = ctk.CTkEntry(form, placeholder_text="Stok awal")
        self.stok_awal.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Simpan equipment", command=self.tambah_equipment
        ).pack(fill="x", padx=10, pady=8)

        ctk.CTkLabel(
            form, text="Ubah stok",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(18, 4))
        self.equipment_terpilih = ctk.CTkComboBox(form, values=[""])
        self.equipment_terpilih.pack(fill="x", padx=10, pady=5)
        self.perubahan_stok = ctk.CTkEntry(
            form, placeholder_text="Jumlah perubahan, contoh 2 atau -1"
        )
        self.perubahan_stok.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Ubah stok", command=self.ubah_stok
        ).pack(fill="x", padx=10, pady=5)

        daftar = ctk.CTkFrame(self.tab_equipment)
        daftar.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            daftar, text="Daftar equipment",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(8, 2))
        self.cari_equipment_entry = ctk.CTkEntry(
            daftar, placeholder_text="Cari nama equipment"
        )
        self.cari_equipment_entry.pack(fill="x", padx=8, pady=5)
        ctk.CTkButton(
            daftar, text="Cari", command=self.cari_equipment
        ).pack(fill="x", padx=8, pady=4)
        ctk.CTkButton(
            daftar, text="Tampilkan semua", command=self.perbarui_equipment
        ).pack(fill="x", padx=8, pady=4)
        self.kotak_equipment = self.buat_kotak_teks(daftar)

    def buat_tab_reservasi(self):
        self.tab_reservasi.grid_columnconfigure(0, weight=1)
        self.tab_reservasi.grid_columnconfigure(1, weight=1)
        form = ctk.CTkFrame(self.tab_reservasi)
        form.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            form, text="Buat reservasi",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(10, 4))
        self.event_reservasi = ctk.CTkComboBox(form, values=[""])
        self.event_reservasi.pack(fill="x", padx=10, pady=5)
        self.prioritas_reservasi = ctk.CTkComboBox(
            form, values=PRIORITAS_TERSEDIA
        )
        self.prioritas_reservasi.set("Sedang")
        self.prioritas_reservasi.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Buat reservasi", command=self.buat_reservasi
        ).pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Tambah equipment ke reservasi",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(20, 4))
        self.reservasi_terpilih = ctk.CTkComboBox(form, values=[""])
        self.reservasi_terpilih.pack(fill="x", padx=10, pady=5)
        self.equipment_reservasi = ctk.CTkComboBox(form, values=[""])
        self.equipment_reservasi.pack(fill="x", padx=10, pady=5)
        self.quantity_reservasi = ctk.CTkEntry(
            form, placeholder_text="Quantity"
        )
        self.quantity_reservasi.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Tambah equipment", command=self.tambah_detail
        ).pack(fill="x", padx=10, pady=5)

        self.status_reservasi = ctk.CTkComboBox(
            form, values=["Approved", "Cancelled", "Completed"]
        )
        self.status_reservasi.set("Approved")
        self.status_reservasi.pack(fill="x", padx=10, pady=(18, 5))
        ctk.CTkButton(
            form, text="Ubah status", command=self.ubah_status_reservasi
        ).pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Ajukan persetujuan (Auto Waitlist)",
            command=self.ajukan_persetujuan_reservasi
        ).pack(fill="x", padx=10, pady=5)
        self.ubah_prioritas_combo = ctk.CTkComboBox(
            form, values=PRIORITAS_TERSEDIA
        )
        self.ubah_prioritas_combo.set("Tinggi")
        self.ubah_prioritas_combo.pack(fill="x", padx=10, pady=(12, 5))
        ctk.CTkButton(
            form, text="Ubah prioritas",
            command=self.ubah_prioritas_reservasi
        ).pack(fill="x", padx=10, pady=5)

        daftar = ctk.CTkFrame(self.tab_reservasi)
        daftar.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            daftar, text="Daftar reservasi",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(8, 2))
        ctk.CTkButton(
            daftar, text="Muat ulang", command=self.perbarui_reservasi
        ).pack(fill="x", padx=8, pady=5)
        self.kotak_reservasi = self.buat_kotak_teks(daftar)

    def buat_tab_antrean(self):
        self.tab_antrean.grid_columnconfigure(0, weight=1)
        self.tab_antrean.grid_columnconfigure(1, weight=1)
        self.tab_antrean.grid_rowconfigure(0, weight=1)

        panel_pending = ctk.CTkFrame(self.tab_antrean)
        panel_pending.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            panel_pending, text="Antrean Prioritas (Pending)",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(8, 2))
        ctk.CTkLabel(
            panel_pending,
            text="Urutan: Prioritas (Tinggi/Sedang/Rendah), tanggal event terdekat, lalu FIFO",
            text_color="gray"
        ).pack(pady=(0, 6))
        tombol_pending = ctk.CTkFrame(panel_pending, fg_color="transparent")
        tombol_pending.pack(fill="x", padx=8, pady=4)
        ctk.CTkButton(
            tombol_pending, text="Proses Teratas",
            command=self.proses_antrean_berikutnya
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(
            tombol_pending, text="Proses Semua",
            command=self.proses_semua_antrean
        ).pack(side="left", expand=True, fill="x", padx=4)
        ctk.CTkButton(
            tombol_pending, text="Muat ulang",
            command=self.perbarui_antrean
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))
        self.kotak_antrean = self.buat_kotak_teks(panel_pending)

        panel_waitlist = ctk.CTkFrame(self.tab_antrean)
        panel_waitlist.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            panel_waitlist, text="Waitlist (Menunggu Stok)",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(8, 2))
        ctk.CTkLabel(
            panel_waitlist,
            text="Otomatis dipromosikan menjadi Approved saat stok mencukupi",
            text_color="gray"
        ).pack(pady=(0, 6))
        tombol_waitlist = ctk.CTkFrame(panel_waitlist, fg_color="transparent")
        tombol_waitlist.pack(fill="x", padx=8, pady=4)
        ctk.CTkButton(
            tombol_waitlist, text="Proses Waitlist",
            command=self.proses_waitlist
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(
            tombol_waitlist, text="Muat ulang",
            command=self.perbarui_antrean
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))
        self.kotak_waitlist = self.buat_kotak_teks(panel_waitlist)

    def buat_tab_penyerahan(self):
        self.tab_penyerahan.grid_columnconfigure(0, weight=1)
        self.tab_penyerahan.grid_columnconfigure(1, weight=1)
        self.tab_penyerahan.grid_rowconfigure(0, weight=1)

        form = ctk.CTkFrame(self.tab_penyerahan)
        form.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            form, text="Buat penyerahan",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(10, 4))
        self.reservasi_penyerahan = ctk.CTkComboBox(form, values=[""])
        self.reservasi_penyerahan.pack(fill="x", padx=10, pady=5)
        self.prioritas_penyerahan = ctk.CTkComboBox(
            form, values=["Ikuti Reservasi"] + PRIORITAS_TERSEDIA
        )
        self.prioritas_penyerahan.set("Ikuti Reservasi")
        self.prioritas_penyerahan.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Buat penyerahan", command=self.buat_penyerahan
        ).pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Kelola penyerahan & prioritas",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(18, 4))
        self.penyerahan_terpilih = ctk.CTkComboBox(form, values=[""])
        self.penyerahan_terpilih.pack(fill="x", padx=10, pady=5)
        self.equipment_penyerahan = ctk.CTkComboBox(form, values=[""])
        self.equipment_penyerahan.pack(fill="x", padx=10, pady=5)
        self.quantity_penyerahan = ctk.CTkEntry(
            form, placeholder_text="Quantity"
        )
        self.quantity_penyerahan.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Tambah equipment", command=self.tambah_detail_penyerahan
        ).pack(fill="x", padx=10, pady=5)

        self.prioritas_ubah_penyerahan = ctk.CTkComboBox(
            form, values=PRIORITAS_TERSEDIA
        )
        self.prioritas_ubah_penyerahan.set("Tinggi")
        self.prioritas_ubah_penyerahan.pack(fill="x", padx=10, pady=(14, 5))
        ctk.CTkButton(
            form, text="Ubah prioritas penyerahan",
            command=self.ubah_prioritas_penyerahan
        ).pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(
            form, text="Proses Penyerahan Teratas",
            command=self.proses_penyerahan_berikutnya
        ).pack(fill="x", padx=10, pady=5)

        daftar = ctk.CTkFrame(self.tab_penyerahan)
        daftar.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            daftar, text="Antrean Prioritas & Daftar Penyerahan",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(8, 2))
        ctk.CTkButton(
            daftar, text="Muat ulang", command=self.perbarui_penyerahan
        ).pack(fill="x", padx=8, pady=5)
        self.kotak_penyerahan = self.buat_kotak_teks(daftar)

    def perbarui_semua(self):
        self.perbarui_event()
        self.perbarui_equipment()
        self.perbarui_reservasi()
        self.perbarui_antrean()
        self.perbarui_penyerahan()

    def perbarui_event(self):
        daftar = self.event_service.list_event(False)
        baris = []
        pilihan = []
        for event in daftar:
            pilihan.append(f"{event.event_id} - {event.nama}")
            baris.append(
                f"{event.event_id} | {event.nama} | {event.status} | "
                f"{event.start_date.strftime('%d-%m-%Y')} sampai "
                f"{event.end_date.strftime('%d-%m-%Y')}"
            )
        if len(pilihan) == 0:
            pilihan = [""]
        self.event_terpilih.configure(values=pilihan)
        self.event_terpilih.set(pilihan[0])
        self.event_reservasi.configure(values=pilihan)
        self.event_reservasi.set(pilihan[0])
        self.isi_kotak_teks(self.kotak_event, "\n".join(baris))

    def perbarui_equipment(self):
        daftar = self.gudang_service.list_equipment(False)
        pilihan = []
        baris = []
        for equipment in daftar:
            pilihan.append(f"{equipment.equipment_id} - {equipment.nama}")
            stok = self.gudang_service.stok_equipment(equipment)
            baris.append(
                f"{equipment.equipment_id} | {equipment.nama} | "
                f"{equipment.get_kategori()} | {equipment.status} | stok {stok}"
            )
        if len(pilihan) == 0:
            pilihan = [""]
        self.equipment_terpilih.configure(values=pilihan)
        self.equipment_terpilih.set(pilihan[0])
        self.equipment_reservasi.configure(values=pilihan)
        self.equipment_reservasi.set(pilihan[0])
        self.equipment_penyerahan.configure(values=pilihan)
        self.equipment_penyerahan.set(pilihan[0])
        self.isi_kotak_teks(self.kotak_equipment, "\n".join(baris))

    def perbarui_reservasi(self):
        daftar = self.reservasi_service.list_reservasi(False)
        pilihan = []
        baris = []
        for reservasi in daftar:
            pilihan.append(
                f"{reservasi.reservasi_id} - {reservasi.event.nama}"
            )
            baris.append(
                f"{reservasi.reservasi_id} | {reservasi.event.nama} | "
                f"Prioritas: {reservasi.prioritas} | {reservasi.status}"
            )
            for detail in reservasi.daftar_detail:
                baris.append(
                    f"  {detail.equipment.nama} - {detail.quantity}"
                )
        if len(pilihan) == 0:
            pilihan = [""]
        self.reservasi_terpilih.configure(values=pilihan)
        self.reservasi_terpilih.set(pilihan[0])
        self.reservasi_penyerahan.configure(values=pilihan)
        self.reservasi_penyerahan.set(pilihan[0])
        self.isi_kotak_teks(self.kotak_reservasi, "\n".join(baris))

    def format_daftar_antrean(self, daftar, pesan_kosong):
        if len(daftar) == 0:
            return pesan_kosong
        baris = []
        for indeks, reservasi in enumerate(daftar, start=1):
            nama_event = (
                reservasi.event.nama if reservasi.event is not None else "-"
            )
            mulai = (
                reservasi.event.start_date.strftime("%d-%m-%Y")
                if reservasi.event is not None else "-"
            )
            pengajuan = reservasi.tanggal_reservasi.strftime("%d-%m-%Y %H:%M")
            baris.append(
                f"#{indeks} [{reservasi.prioritas}] | {reservasi.reservasi_id} | "
                f"{nama_event} | Mulai: {mulai} | Pengajuan: {pengajuan} | "
                f"{reservasi.status}"
            )
            for detail in reservasi.daftar_detail:
                baris.append(f"   - {detail.equipment.nama} x {detail.quantity}")
        return "\n".join(baris)

    def perbarui_antrean(self):
        daftar_pending = self.reservasi_service.lihat_antrean_prioritas(False)
        daftar_waitlist = self.reservasi_service.lihat_waitlist(False)
        self.isi_kotak_teks(
            self.kotak_antrean,
            self.format_daftar_antrean(daftar_pending, "Antrean prioritas kosong")
        )
        self.isi_kotak_teks(
            self.kotak_waitlist,
            self.format_daftar_antrean(daftar_waitlist, "Waitlist kosong")
        )

    def perbarui_penyerahan(self):
        antrean = self.penyerahan_service.lihat_antrean_penyerahan(False)
        semua = self.penyerahan_service.list_penyerahan(False)
        pilihan = [
            f"{p.penyerahan_id} - {p.reservasi.reservasi_id}" for p in semua
        ] or [""]
        self.penyerahan_terpilih.configure(values=pilihan)
        self.penyerahan_terpilih.set(pilihan[0])
        baris = ["=== Antrean Prioritas Penyerahan ==="]
        if len(antrean) == 0:
            baris.append("Antrean penyerahan kosong")
        else:
            for indeks, p in enumerate(antrean, start=1):
                nama_event = (
                    p.reservasi.event.nama
                    if p.reservasi is not None and p.reservasi.event is not None
                    else "-"
                )
                baris.append(
                    f"#{indeks} [{p.prioritas}] | {p.penyerahan_id} | "
                    f"{p.reservasi.reservasi_id} ({nama_event}) | "
                    f"{p.status or 'Menunggu'}"
                )
        baris.append("\n=== Semua Penyerahan ===")
        for p in semua:
            baris.append(
                f"{p.penyerahan_id} | {p.reservasi.reservasi_id} | "
                f"Prioritas: {p.prioritas} | {p.status or 'Menunggu'}"
            )
            for detail in p.list_equipment:
                baris.append(f"   - {detail.equipment.nama} x {detail.quantity}")
        self.isi_kotak_teks(self.kotak_penyerahan, "\n".join(baris))

    def buat_event(self):
        nim = self.nim_pj.get().strip()
        nama_pj = self.nama_pj.get().strip()
        prodi_pj = self.prodi_pj.get().strip()
        fakultas_pj = self.fakultas_pj.get().strip()
        nama = self.nama_event.get().strip()
        deskripsi = self.deskripsi_event.get().strip()
        prodi = self.prodi_event.get().strip()
        lokasi = self.lokasi_event.get().strip()
        mulai = validasi_tanggal(self.mulai_event.get().strip())
        selesai = validasi_tanggal(self.selesai_event.get().strip())
        if not all([nim, nama_pj, prodi_pj, fakultas_pj, nama, prodi, lokasi]):
            messagebox.showerror("Data belum lengkap", "Isi semua data event dan penanggung jawab")
            return
        if mulai is None or selesai is None:
            messagebox.showerror("Tanggal tidak valid", "Gunakan format dd-mm-yyyy")
            return
        nomor = 1
        event_id = generate_id("EVT", nomor)
        while self.event_service.cari_event(event_id) is not None:
            nomor += 1
            event_id = generate_id("EVT", nomor)
        penanggung_jawab = PenanggungJawab(
            nim, nama_pj, prodi_pj, fakultas_pj
        )
        try:
            self.event_service.buat_event(
                event_id, nama, deskripsi, prodi, lokasi, mulai, selesai,
                penanggung_jawab
            )
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Event berhasil disimpan")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal menyimpan event", str(kesalahan))

    def hapus_event(self):
        event_id = self.event_terpilih.get().split(" - ", 1)[0]
        if not event_id:
            messagebox.showerror("Data tidak ditemukan", "Pilih event terlebih dahulu")
            return
        try:
            self.event_service.hapus_event(event_id)
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Event berhasil dihapus")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal menghapus event", str(kesalahan))

    def tambah_equipment(self):
        nama = self.nama_equipment.get().strip()
        deskripsi = self.deskripsi_equipment.get().strip()
        kategori = self.kategori_equipment.get()
        nilai_khusus = self.detail_equipment.get().strip()
        try:
            stok = int(self.stok_awal.get())
            if not nama:
                raise ValueError("Nama equipment harus diisi")
            nomor = 1
            equipment_id = generate_id("EQP", nomor)
            while self.gudang_service.cari_equipment_id(equipment_id) is not None:
                nomor += 1
                equipment_id = generate_id("EQP", nomor)
            if kategori == "Audio":
                equipment = AudioEquipment(
                    equipment_id, nama, deskripsi, nilai_khusus
                )
            elif kategori == "Visual":
                equipment = VisualEquipment(
                    equipment_id, nama, deskripsi, nilai_khusus
                )
            elif kategori == "Furniture":
                equipment = Furniture(
                    equipment_id, nama, deskripsi, nilai_khusus
                )
            else:
                equipment = Equipment(equipment_id, nama, deskripsi)
            self.gudang_service.tambah_equipment(equipment, stok)
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Equipment berhasil disimpan")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal menyimpan equipment", str(kesalahan))

    def cari_equipment(self):
        kata_kunci = self.cari_equipment_entry.get().strip()
        daftar = self.gudang_service.cari_equipment(kata_kunci)
        baris = []
        for equipment in daftar:
            stok = self.gudang_service.stok_equipment(equipment)
            baris.append(
                f"{equipment.equipment_id} | {equipment.nama} | "
                f"{equipment.get_kategori()} | {equipment.status} | stok {stok}"
            )
        self.isi_kotak_teks(self.kotak_equipment, "\n".join(baris))

    def ubah_stok(self):
        equipment_id = self.equipment_terpilih.get().split(" - ", 1)[0]
        equipment = self.gudang_service.cari_equipment_id(equipment_id)
        if equipment is None:
            messagebox.showerror("Data tidak ditemukan", "Pilih equipment terlebih dahulu")
            return
        try:
            jumlah = int(self.perubahan_stok.get())
            self.gudang_service.update_stok(equipment, jumlah)
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Stok berhasil diperbarui")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal mengubah stok", str(kesalahan))

    def buat_reservasi(self):
        event_id = self.event_reservasi.get().split(" - ", 1)[0]
        event = self.event_service.cari_event(event_id)
        if event is None:
            messagebox.showerror("Data tidak ditemukan", "Pilih event terlebih dahulu")
            return
        nomor = 1
        reservasi_id = generate_id("RSV", nomor)
        while self.reservasi_service.cari_reservasi(reservasi_id) is not None:
            nomor += 1
            reservasi_id = generate_id("RSV", nomor)
        try:
            self.reservasi_service.buat_reservasi(
                reservasi_id, event, datetime.now(),
                prioritas=self.prioritas_reservasi.get()
            )
            self.perbarui_semua()
            messagebox.showinfo(
                "Berhasil", f"Reservasi berhasil dibuat dengan ID {reservasi_id}"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal membuat reservasi", str(kesalahan))

    def tambah_detail(self):
        reservasi_id = self.reservasi_terpilih.get().split(" - ", 1)[0]
        equipment_id = self.equipment_reservasi.get().split(" - ", 1)[0]
        reservasi = self.reservasi_service.cari_reservasi(reservasi_id)
        equipment = self.gudang_service.cari_equipment_id(equipment_id)
        if reservasi is None or equipment is None:
            messagebox.showerror(
                "Data tidak ditemukan", "Pilih reservasi dan equipment"
            )
            return
        try:
            quantity = int(self.quantity_reservasi.get())
            self.reservasi_service.tambah_detail(
                reservasi_id, equipment, quantity
            )
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Equipment ditambahkan ke reservasi")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal menambah detail", str(kesalahan))

    def ubah_status_reservasi(self):
        reservasi_id = self.reservasi_terpilih.get().split(" - ", 1)[0]
        if not reservasi_id:
            messagebox.showerror(
                "Data tidak ditemukan", "Pilih reservasi terlebih dahulu"
            )
            return
        try:
            self.reservasi_service.ubah_status(
                reservasi_id, self.status_reservasi.get()
            )
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Status reservasi diperbarui")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal mengubah status", str(kesalahan))

    def ajukan_persetujuan_reservasi(self):
        reservasi_id = self.reservasi_terpilih.get().split(" - ", 1)[0]
        if not reservasi_id:
            messagebox.showerror(
                "Data tidak ditemukan", "Pilih reservasi terlebih dahulu"
            )
            return
        try:
            reservasi = self.reservasi_service.ajukan_persetujuan(reservasi_id)
            self.perbarui_semua()
            messagebox.showinfo(
                "Berhasil",
                f"Reservasi {reservasi.reservasi_id} berstatus {reservasi.status}"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal memproses reservasi", str(kesalahan))

    def proses_antrean_berikutnya(self):
        try:
            reservasi = self.reservasi_service.proses_antrean_berikutnya()
            self.perbarui_semua()
            messagebox.showinfo(
                "Antrean Diproses",
                f"Reservasi {reservasi.reservasi_id} diproses -> {reservasi.status}"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal memproses antrean", str(kesalahan))

    def proses_semua_antrean(self):
        try:
            hasil = self.reservasi_service.proses_semua_antrean()
            self.perbarui_semua()
            if len(hasil) == 0:
                messagebox.showinfo("Info", "Antrean prioritas kosong")
                return
            ringkasan = "\n".join(
                f"{r.reservasi_id} -> {r.status}" for r in hasil
            )
            messagebox.showinfo("Antrean Diproses", ringkasan)
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal memproses antrean", str(kesalahan))

    def proses_waitlist(self):
        try:
            dipromosikan = self.reservasi_service.proses_waitlist()
            self.perbarui_semua()
            if len(dipromosikan) == 0:
                messagebox.showinfo(
                    "Info", "Tidak ada waitlist yang dapat dipromosikan"
                )
                return
            ringkasan = "\n".join(
                f"{r.reservasi_id} -> {r.status}" for r in dipromosikan
            )
            messagebox.showinfo("Waitlist Dipromosikan", ringkasan)
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal memproses waitlist", str(kesalahan))

    def ubah_prioritas_reservasi(self):
        reservasi_id = self.reservasi_terpilih.get().split(" - ", 1)[0]
        if not reservasi_id:
            messagebox.showerror(
                "Data tidak ditemukan", "Pilih reservasi terlebih dahulu"
            )
            return
        try:
            reservasi = self.reservasi_service.ubah_prioritas(
                reservasi_id, self.ubah_prioritas_combo.get()
            )
            self.perbarui_semua()
            messagebox.showinfo(
                "Berhasil",
                f"Prioritas {reservasi.reservasi_id} diubah menjadi {reservasi.prioritas}"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal mengubah prioritas", str(kesalahan))

    def buat_penyerahan(self):
        reservasi_id = self.reservasi_penyerahan.get().split(" - ", 1)[0]
        reservasi = self.reservasi_service.cari_reservasi(reservasi_id)
        if reservasi is None:
            messagebox.showerror("Data tidak ditemukan", "Pilih reservasi terlebih dahulu")
            return
        pilihan_prioritas = self.prioritas_penyerahan.get()
        prioritas = (
            None if pilihan_prioritas == "Ikuti Reservasi" else pilihan_prioritas
        )
        nomor = 1
        penyerahan_id = generate_id("PNY", nomor)
        while self.penyerahan_service.cari_penyerahan(penyerahan_id) is not None:
            nomor += 1
            penyerahan_id = generate_id("PNY", nomor)
        try:
            penyerahan = self.penyerahan_service.buat_penyerahan(
                penyerahan_id, reservasi, datetime.now(), prioritas=prioritas
            )
            self.perbarui_semua()
            messagebox.showinfo(
                "Berhasil",
                f"Penyerahan {penyerahan.penyerahan_id} dibuat (Prioritas: {penyerahan.prioritas})"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal membuat penyerahan", str(kesalahan))

    def tambah_detail_penyerahan(self):
        penyerahan_id = self.penyerahan_terpilih.get().split(" - ", 1)[0]
        equipment_id = self.equipment_penyerahan.get().split(" - ", 1)[0]
        penyerahan = self.penyerahan_service.cari_penyerahan(penyerahan_id)
        equipment = self.gudang_service.cari_equipment_id(equipment_id)
        if penyerahan is None or equipment is None:
            messagebox.showerror(
                "Data tidak ditemukan", "Pilih penyerahan dan equipment"
            )
            return
        try:
            quantity = int(self.quantity_penyerahan.get())
            self.penyerahan_service.tambah_detail(
                penyerahan_id, equipment, quantity
            )
            self.perbarui_semua()
            messagebox.showinfo("Berhasil", "Equipment ditambahkan ke penyerahan")
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal menambah equipment", str(kesalahan))

    def ubah_prioritas_penyerahan(self):
        penyerahan_id = self.penyerahan_terpilih.get().split(" - ", 1)[0]
        if not penyerahan_id:
            messagebox.showerror(
                "Data tidak ditemukan", "Pilih penyerahan terlebih dahulu"
            )
            return
        try:
            penyerahan = self.penyerahan_service.ubah_prioritas(
                penyerahan_id, self.prioritas_ubah_penyerahan.get()
            )
            self.perbarui_semua()
            messagebox.showinfo(
                "Berhasil",
                f"Prioritas {penyerahan.penyerahan_id} diubah menjadi {penyerahan.prioritas}"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal mengubah prioritas", str(kesalahan))

    def proses_penyerahan_berikutnya(self):
        try:
            penyerahan = self.penyerahan_service.proses_penyerahan_berikutnya()
            self.perbarui_semua()
            messagebox.showinfo(
                "Penyerahan Diproses",
                f"Penyerahan {penyerahan.penyerahan_id} diproses -> {penyerahan.status}"
            )
        except (ValueError, OSError) as kesalahan:
            messagebox.showerror("Gagal memproses penyerahan", str(kesalahan))


def jalankan_gui():
    aplikasi = AplikasiEventEquipment()
    aplikasi.mainloop()
