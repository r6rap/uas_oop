from models.equipment import Equipment
from models.equipment_khusus import AudioEquipment, Furniture, VisualEquipment


class EquipmentService:
    kategori_valid = ["Umum", "Audio", "Visual", "Furniture"]

    def __init__(self, gudang_service=None):
        self.gudang_service = gudang_service
        self.equipment_list = []
        self.next_id = 1

    def _validasi_admin(self, user):
        if user is not None and getattr(user, "role", None) != "admin":
            raise PermissionError("Hanya admin yang dapat mengelola equipment")

    def buat_equipment(
        self,
        nama,
        stok_total,
        kategori="Umum",
        detail_khusus="",
        status="Active",
        bobot=None,
        user=None,
    ):
        self._validasi_admin(user)

        nama = nama.strip()
        if not nama:
            raise ValueError("Nama equipment tidak boleh kosong")
        if stok_total < 0:
            raise ValueError("Stok total tidak boleh negatif")
        if status not in Equipment.status_tersedia:
            raise ValueError(f"Status tidak valid. Pilih dari: {Equipment.status_tersedia}")
        if kategori not in self.kategori_valid:
            raise ValueError(f"Kategori tidak valid. Pilih dari: {self.kategori_valid}")

        if kategori == "Audio":
            if not detail_khusus:
                raise ValueError("Tipe perangkat wajib diisi untuk kategori Audio")
            eq = AudioEquipment(
                self.next_id,
                nama,
                stok_total,
                tipe_perangkat=detail_khusus,
                status=status,
                bobot=4 if bobot is None else bobot,
            )
        elif kategori == "Visual":
            if not detail_khusus:
                raise ValueError("Ukuran layar wajib diisi untuk kategori Visual")
            eq = VisualEquipment(
                self.next_id,
                nama,
                stok_total,
                ukuran_layar=detail_khusus,
                status=status,
                bobot=6 if bobot is None else bobot,
            )
        elif kategori == "Furniture":
            if not detail_khusus:
                raise ValueError("Material wajib diisi untuk kategori Furniture")
            eq = Furniture(
                self.next_id,
                nama,
                stok_total,
                material=detail_khusus,
                status=status,
                bobot=2 if bobot is None else bobot,
            )
        else:
            eq = Equipment(
                self.next_id,
                nama,
                stok_total,
                status=status,
                bobot=1 if bobot is None else bobot,
            )

        self.equipment_list.append(eq)
        if self.gudang_service is not None:
            self.gudang_service.tambah_equipment(eq)

        self.next_id += 1
        return eq

    def get_by_id(self, equipment_id):
        for eq in self.equipment_list:
            if eq.equipment_id == equipment_id:
                return eq
        return None

    def ubah_status(self, equipment_id, status_baru, user=None):
        self._validasi_admin(user)
        eq = self.get_by_id(equipment_id)
        if not eq:
            raise ValueError(f"Equipment ID {equipment_id} tidak ditemukan")
        if status_baru not in Equipment.status_tersedia:
            raise ValueError(f"Status tidak valid. Pilih dari: {Equipment.status_tersedia}")
        eq.status = status_baru
        return eq

    def list_equipment(self, kategori=None):
        if kategori:
            return [eq for eq in self.equipment_list if eq.get_kategori() == kategori]
        return self.equipment_list