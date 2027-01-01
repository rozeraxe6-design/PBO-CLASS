"""Pengelola kumpulan frame RAM untuk satu sesi simulasi."""

from __future__ import annotations

from exceptions import SimulationError
from models.memory_frame import MemoryFrame


class FrameManager:
    """Memiliki dan mengendalikan seluruh objek :class:`MemoryFrame`.

    Kelas ini hanya bertanggung jawab atas keadaan frame (isi, slot kosong,
    penggantian isi frame). Kebijakan memilih frame korban tetap menjadi
    tanggung jawab objek algoritma.
    """

    def __init__(self, frame_count: int) -> None:
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 1:
            raise ValueError("Jumlah frame RAM minimal 1.")
        self._frames: list[MemoryFrame] = [
            MemoryFrame(slot_number) for slot_number in range(1, frame_count + 1)
        ]

    @property
    def frame_count(self) -> int:
        return len(self._frames)

    @property
    def frames(self) -> tuple[MemoryFrame, ...]:
        """Salinan tuple dari seluruh frame (tidak membuka list internal)."""
        return tuple(self._frames)

    @property
    def loaded_frames(self) -> tuple[MemoryFrame, ...]:
        """Frame yang sedang berisi halaman."""
        return tuple(frame for frame in self._frames if not frame.is_empty)

    @property
    def is_full(self) -> bool:
        return all(not frame.is_empty for frame in self._frames)

    @property
    def has_empty_frame(self) -> bool:
        return any(frame.is_empty for frame in self._frames)

    def contains(self, page_number: int) -> bool:
        """Mengembalikan True jika halaman sudah berada di salah satu frame."""
        return any(frame.page_number == page_number for frame in self._frames)

    def load_into_empty(self, page_number: int, step_number: int) -> MemoryFrame:
        """Mengisi frame kosong pertama dan mengembalikan frame tersebut."""
        if self.is_full:
            raise SimulationError("Frame sudah penuh; gunakan replace() untuk mengganti halaman.")
        for frame in self._frames:
            if frame.is_empty:
                frame.load(page_number, step_number)
                return frame
        raise SimulationError("Tidak ada frame kosong yang tersedia.")

    def replace(self, victim: MemoryFrame, page_number: int, step_number: int) -> None:
        """Mengganti isi frame korban dengan halaman baru."""
        if victim not in self._frames:
            raise SimulationError("Frame yang dipilih bukan bagian dari pengelola frame ini.")
        if victim.is_empty:
            raise SimulationError("Frame yang akan diganti tidak boleh kosong.")
        if self.contains(page_number):
            raise SimulationError(f"Halaman {page_number} sudah berada di dalam frame.")
        victim.load(page_number, step_number)

    def snapshot(self) -> tuple[int | None, ...]:
        """Potret isi semua frame sesuai urutan kolom Frame 1..N."""
        return tuple(frame.page_number for frame in self._frames)

    def reset(self) -> None:
        """Mengosongkan seluruh frame agar simulasi dapat dijalankan ulang."""
        for frame in self._frames:
            frame.clear()
