from datetime import datetime

from models.equipment import Equipment
from models.event import Event
from services.denda_service import DendaService
from services.gudang_service import GudangService
from services.laporan_service import LaporanService
from services.pengembalian_service import PengembalianService
from services.penyerahan_service import PenyerahanService
from services.penyimpanan_service import GudangStorage  # sesuaikan jika beda file
from services.reservasi_service import ReservasiService


def garis(judul):
    print(f"\n{'=' * 15} {judul} {'=' * 15}")


def main():
    # Inisialisasi semua service
    gudang_service = GudangService()
    reservasi_service = ReservasiService()
    penyerahan_service = PenyerahanService()
    pengembalian_service = PengembalianService()
    denda_service = DendaService()
    gudang_storage = GudangStorage("data/gudang.json")
    laporan_service = LaporanService("laporan")

    # 1. GUDANG & EQUIPMENT
    garis("1. SETUP GUDANG & EQUIPMENT")
    mic = Equipment(1, "Mic Wireless", stok_total=5, status="Active", bobot=3)
    proyektor = Equipment(2, "Proyektor", stok_total=3, status="Active", bobot=5)
    kursi = Equipment(3, "Kursi Lipat", stok_total=50, status="Active", bobot=1)

    gudang_service.tambah_equipment(mic)
    gudang_service.tambah_equipment(proyektor)
    gudang_service.tambah_equipment(kursi)

    # Simpan & cek load JSON
    gudang_storage.simpan_equipment(gudang_service.list_semua_equipment())
    loaded_eq = gudang_storage.muat_equipment()
    print(f"Equipment tersimpan & dimuat ulang dari JSON: {len(loaded_eq)} item")
    for eq in loaded_eq:
        print(f"  - [{eq.equipment_id}] {eq.nama} | Stok: {eq.stok_total} | Bobot: {eq.bobot} | Status: {eq.status}")

    # 2. EVENT & RESERVASI (PRIORITY QUEUE + FIFO)
    garis("2. EVENT & RESERVASI (PRIORITY QUEUE)")
    event_a = Event(
        event_id=1,
        nama="Seminar Nasional",
        deskripsi="Seminar TI",
        prodi="Informatika",
        lokasi="Auditorium",
        start_date=datetime(2026, 12, 25),
        end_date=datetime(2026, 12, 25),
        bobot_prioritas=10,
        status="Draft",
    )
    event_b = Event(
        event_id=2,
        nama="Workshop Desain",
        deskripsi="UI/UX Workshop",
        prodi="DKV",
        lokasi="Ruang 201",
        start_date=datetime(2026, 12, 25),  # Tanggal bentrok dengan Event A
        end_date=datetime(2026, 12, 25),
        bobot_prioritas=10,
        status="Draft",
    )
    event_c = Event(
        event_id=3,
        nama="Rapat Himpunan",
        deskripsi="Rapat akhir tahun",
        prodi="Informatika",
        lokasi="Ruang 101",
        start_date=datetime(2026, 12, 28),  # Tidak bentrok
        end_date=datetime(2026, 12, 28),
        bobot_prioritas=2,
        status="Draft",
    )

    # Res A: bobot 10 + 2*3 = 16 (masuk 20 Des)
    res_a = reservasi_service.buat_reservasi(event_a, "2026-12-20T09:00:00")
    reservasi_service.tambah_equipment_ke_reservasi(res_a.reservasi_id, mic, 4)

    # Res B: bobot 10 + 2*3 = 16 (masuk 21 Des -> kalah FIFO dari A jika bobot sama)
    res_b = reservasi_service.buat_reservasi(event_b, "2026-12-21T09:00:00")
    reservasi_service.tambah_equipment_ke_reservasi(res_b.reservasi_id, mic, 2)

    # Res C: bobot 2 + 3*5 + 10*1 = 27 (tertinggi)
    res_c = reservasi_service.buat_reservasi(event_c, "2026-12-22T09:00:00")
    reservasi_service.tambah_equipment_ke_reservasi(res_c.reservasi_id, proyektor, 3)
    reservasi_service.tambah_equipment_ke_reservasi(res_c.reservasi_id, kursi, 10)

    print("Urutan Priority Queue (Pending):")
    for idx, r in enumerate(reservasi_service.get_priority_queue(), start=1):
        print(
            f"  {idx}. Res #{r.reservasi_id} | {r.event.nama} | "
            f"Bobot: {r.hitung_bobot_kerugian()} | Tgl Res: {r.tanggal_reservasi}"
        )

    # Setujui Res A (4 mic dari 5 -> sisa 1 di tanggal 25 Des)
    reservasi_service.setujui_reservasi(res_a.reservasi_id)
    print(f"\nRes #{res_a.reservasi_id} disetujui -> Status: {res_a.status}")

    # Coba setujui Res B (minta 2 mic di tanggal bentrok, sisa cuma 1) -> harus gagal
    try:
        reservasi_service.setujui_reservasi(res_b.reservasi_id)
    except ValueError as e:
        print(f"Res #{res_b.reservasi_id} ditolak sistem (sesuai harapan): {e}")

    # 3. PENYERAHAN
    garis("3. PENYERAHAN BARANG")
    penyerahan = penyerahan_service.buat_penyerahan(
        res_a, penerima="Budi (PJ Seminar)", petugas="Admin Gudang", tanggal_penyerahan="2026-12-25T07:00:00"
    )
    penyerahan_service.catat_barang_diserahkan(penyerahan.penyerahan_id, mic, 4, kondisi_awal="Baik")
    penyerahan_service.konfirmasi_penyerahan(penyerahan.penyerahan_id)
    print(f"Penyerahan #{penyerahan.penyerahan_id} selesai -> Status: {penyerahan.status}")

    # 4. PENGEMBALIAN (TERLAMBAT 2 HARI + 1 MIC RUSAK)
    garis("4. PENGEMBALIAN BARANG")
    pengembalian = pengembalian_service.buat_pengembalian(
        res_a, tanggal_kembali="2026-12-27T10:00:00", catatan="Kembali terlambat 2 hari"
    )
    pengembalian_service.catat_barang_kembali(pengembalian.pengembalian_id, mic, 3, kondisi="Baik")
    pengembalian_service.catat_barang_kembali(
        pengembalian.pengembalian_id, mic, 1, kondisi="Rusak", catatan="Receiver mati"
    )
    pengembalian_service.verifikasi_pengembalian(pengembalian.pengembalian_id)
    pengembalian_service.selesaikan_pengembalian(pengembalian.pengembalian_id)
    print(
        f"Pengembalian #{pengembalian.pengembalian_id} -> Status: {pengembalian.status} | "
        f"Terlambat: {pengembalian.hitung_hari_terlambat()} hari | "
        f"Ada rusak/hilang: {pengembalian.ada_kerusakan_atau_hilang()}"
    )
    print(f"Status Reservasi #{res_a.reservasi_id} otomatis berubah menjadi: {res_a.status}")

    # 5. DENDA
    garis("5. DENDA & PELUNASAN")
    d1 = denda_service.buat_denda_keterlambatan(pengembalian, tarif_per_hari=50000, catatan="Telat 2 hari")
    d2 = denda_service.buat_denda_kerusakan(
        pengembalian, mic, jumlah_rusak=1, biaya_perbaikan=75000, catatan="Perbaikan receiver mic"
    )

    total_awal = denda_service.hitung_total_denda_belum_lunas(pengembalian.pengembalian_id)
    print(f"Denda #{d1.denda_id} ({d1.get_jenis_denda()}): Rp{d1.nominal:,} [{d1.status}]")
    print(f"Denda #{d2.denda_id} ({d2.get_jenis_denda()}): Rp{d2.nominal:,} [{d2.status}]")
    print(f"Total belum lunas: Rp{total_awal:,}")

    denda_service.lunasi_denda(d1.denda_id)
    sisa = denda_service.hitung_total_denda_belum_lunas(pengembalian.pengembalian_id)
    print(f"Setelah Denda #{d1.denda_id} dilunasi -> Sisa belum lunas: Rp{sisa:,}")

    # 6. EXPORT LAPORAN CSV
    garis("6. EXPORT LAPORAN CSV")
    path_gudang = laporan_service.export_laporan_gudang_csv(gudang_service.list_semua_equipment())
    path_denda = laporan_service.export_laporan_denda_csv(denda_service.list_denda())
    print(f"Laporan Gudang disimpan ke : {path_gudang}")
    print(f"Laporan Denda disimpan ke  : {path_denda}")


if __name__ == "__main__":
    main()
