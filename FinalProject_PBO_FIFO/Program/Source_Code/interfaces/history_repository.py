"""Kontrak abstrak untuk penyimpanan riwayat simulasi."""

from __future__ import annotations

from abc import ABC, abstractmethod

from models.history_record import HistoryRecord


class HistoryRepository(ABC):
    """Kontrak operasi penyimpanan (persistence) riwayat.

    Service hanya bergantung pada kontrak ini, sehingga media penyimpanan
    (JSON, memori untuk pengujian, dan sebagainya) dapat diganti tanpa
    mengubah logika bisnis.
    """

    @abstractmethod
    def load_all(self) -> list[HistoryRecord]:
        """Mengembalikan seluruh riwayat sesuai urutan penyimpanan."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, record_id: str) -> HistoryRecord | None:
        """Mencari satu riwayat berdasarkan ID; None jika tidak ada."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> str:
        """Menghasilkan ID berikutnya yang belum dipakai."""
        raise NotImplementedError

    @abstractmethod
    def add(self, record: HistoryRecord) -> None:
        """Menambahkan riwayat baru dan menyimpannya secara permanen."""
        raise NotImplementedError

    @abstractmethod
    def update(self, record: HistoryRecord) -> bool:
        """Memperbarui riwayat dengan ID yang sama; True jika berhasil."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, record_id: str) -> bool:
        """Menghapus riwayat berdasarkan ID; True jika ada yang dihapus."""
        raise NotImplementedError
