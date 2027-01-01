"""Implementasi algoritma First In First Out (FIFO)."""

from __future__ import annotations

from exceptions import SimulationError
from interfaces.page_replacement import PageReplacementAlgorithm
from models.frame_manager import FrameManager
from models.memory_frame import MemoryFrame


class FIFOAlgorithm(PageReplacementAlgorithm):
    """Algoritma FIFO: halaman yang paling lama dimuat digantikan lebih dulu.

    Urutan kedatangan dibaca dari ``MemoryFrame.loaded_at_step``. Page hit
    tidak memperbarui nilai tersebut, sehingga halaman yang sering dipakai
    tetap dapat digantikan jika ia adalah yang paling awal masuk.
    """

    @property
    def name(self) -> str:
        return "FIFO"

    def select_victim(self, frame_manager: FrameManager) -> MemoryFrame:
        loaded_frames = frame_manager.loaded_frames
        if not loaded_frames:
            raise SimulationError("Tidak ada halaman di frame untuk dipilih sebagai korban.")

        oldest_frame = loaded_frames[0]
        for frame in loaded_frames[1:]:
            if frame.loaded_at_step < oldest_frame.loaded_at_step:
                oldest_frame = frame
        return oldest_frame
