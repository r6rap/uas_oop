import json
import os
from models.equipment import Equipment


class GudangStorage:
    def __init__(self, filepath="data/gudang.json"):
        self.filepath = filepath

    def simpan_equipment(self, daftar_equipment):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        data = [
            {
                "equipment_id": eq.equipment_id,
                "nama": eq.nama,
                "kategori": eq.get_kategori() if hasattr(eq, "get_kategori") else "Umum",
                "stok_total": eq.stok_total,
                "status": eq.status,
                "bobot": eq.bobot,
            }
            for eq in daftar_equipment
        ]
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def muat_equipment(self):
        if not os.path.exists(self.filepath):
            return []
        with open(self.filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [
            Equipment(
                equipment_id=item["equipment_id"],
                nama=item["nama"],
                stok_total=item["stok_total"],
                status=item["status"],
                bobot=item.get("bobot", 1),
            )
            for item in data
        ]