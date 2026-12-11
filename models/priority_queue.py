import heapq


PRIORITAS_TINGKAT = {
    "Tinggi": 1,
    "Sedang": 2,
    "Rendah": 3,
}
PRIORITAS_TERSEDIA = ["Tinggi", "Sedang", "Rendah"]


def validasi_prioritas(prioritas):
    """Memvalidasi dan menormalkan label prioritas (Tinggi, Sedang, Rendah)."""
    if not isinstance(prioritas, str):
        raise ValueError("Prioritas harus Tinggi, Sedang, atau Rendah")
    nilai = prioritas.strip().capitalize()
    if nilai not in PRIORITAS_TINGKAT:
        raise ValueError("Prioritas harus Tinggi, Sedang, atau Rendah")
    return nilai


class PriorityQueue:
    """Antrean prioritas berbasis min-heap dengan tie-breaker urutan masuk (FIFO)."""

    def __init__(self, key_func=None):
        self._heap = []
        self._counter = 0
        self._key_func = key_func

    def _buat_kunci(self, item):
        if self._key_func is not None:
            return self._key_func(item)
        if hasattr(item, "get_kunci_prioritas"):
            return item.get_kunci_prioritas()
        return item

    def enqueue(self, item):
        """Menambahkan item ke dalam antrean sesuai prioritasnya."""
        kunci = self._buat_kunci(item)
        heapq.heappush(self._heap, (kunci, self._counter, item))
        self._counter += 1

    def dequeue(self):
        """Mengambil dan menghapus item dengan prioritas tertinggi."""
        if self.is_empty():
            raise ValueError("Antrean prioritas kosong")
        _, _, item = heapq.heappop(self._heap)
        return item

    def peek(self):
        """Melihat item dengan prioritas tertinggi tanpa menghapusnya."""
        if self.is_empty():
            return None
        return self._heap[0][2]

    def remove(self, item):
        """Menghapus item tertentu dari antrean jika ditemukan."""
        for i, (_, _, current) in enumerate(self._heap):
            if current == item:
                self._heap.pop(i)
                heapq.heapify(self._heap)
                return True
        return False

    def refresh(self):
        """Menghitung ulang kunci prioritas seluruh item dan menyusun ulang heap."""
        self._heap = [
            (self._buat_kunci(item), urutan, item)
            for _, urutan, item in self._heap
        ]
        heapq.heapify(self._heap)

    def clear(self):
        """Mengosongkan seluruh isi antrean."""
        self._heap.clear()

    def is_empty(self):
        """Mengembalikan True jika antrean kosong."""
        return len(self._heap) == 0

    def to_list(self):
        """Mengembalikan daftar item terurut berdasarkan prioritas tanpa mengubah antrean."""
        self.refresh()
        return [item for _, _, item in sorted(self._heap)]

    def __len__(self):
        return len(self._heap)

    def __contains__(self, item):
        return any(current == item for _, _, current in self._heap)
