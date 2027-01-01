"""Kontrak abstrak untuk algoritma page replacement."""

from __future__ import annotations

from abc import ABC, abstractmethod

from models.frame_manager import FrameManager
from models.memory_frame import MemoryFrame


class PageReplacementAlgorithm(ABC):
    """Kontrak setiap algoritma penggantian halaman.

    Alur umum simulasi (mengecek page hit, mengisi frame kosong, mencatat
    langkah) dijalankan oleh kelas :class:`models.simulation.Simulation`.
    Subclass hanya perlu menentukan kebijakan pemilihan frame korban ketika
    memori sudah penuh.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Nama algoritma yang ditampilkan dan disimpan, misalnya 'FIFO'."""
        raise NotImplementedError

    @abstractmethod
    def select_victim(self, frame_manager: FrameManager) -> MemoryFrame:
        """Memilih frame yang isinya akan digantikan.

        Method ini hanya dipanggil ketika seluruh frame sudah terisi.
        """
        raise NotImplementedError
