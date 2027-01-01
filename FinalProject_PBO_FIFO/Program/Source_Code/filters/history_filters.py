"""Objek-objek kriteria pencarian dan filter riwayat."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from datetime import date, datetime

from models.history_record import HistoryRecord


class HistoryFilter(ABC):
    """Kontrak satu kriteria filter riwayat.

    Subclass mengimplementasikan :meth:`matches` dengan perilaku berbeda,
    sedangkan method konkret :meth:`apply` dipakai bersama untuk menyaring
    daftar riwayat.
    """

    @abstractmethod
    def matches(self, record: HistoryRecord) -> bool:
        """True jika riwayat memenuhi kriteria filter ini."""
        raise NotImplementedError

    def apply(self, records: Iterable[HistoryRecord]) -> list[HistoryRecord]:
        """Mengembalikan riwayat yang cocok dengan urutan tetap terjaga."""
        return [record for record in records if self.matches(record)]


class IdFilter(HistoryFilter):
    """Filter berdasarkan ID riwayat (tidak peka huruf besar/kecil)."""

    def __init__(self, record_id: str) -> None:
        normalized = record_id.strip().upper() if isinstance(record_id, str) else ""
        if not normalized:
            raise ValueError("ID riwayat pada filter tidak boleh kosong.")
        self._record_id: str = normalized

    def matches(self, record: HistoryRecord) -> bool:
        return record.id.strip().upper() == self._record_id


class FrameCountFilter(HistoryFilter):
    """Filter berdasarkan jumlah frame RAM."""

    def __init__(self, frame_count: int) -> None:
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 1:
            raise ValueError("Jumlah frame pada filter minimal 1.")
        self._frame_count: int = frame_count

    def matches(self, record: HistoryRecord) -> bool:
        return record.frame_count == self._frame_count


class PageFaultCountFilter(HistoryFilter):
    """Filter berdasarkan jumlah Page Fault."""

    def __init__(self, page_faults: int) -> None:
        if isinstance(page_faults, bool) or not isinstance(page_faults, int) or page_faults < 0:
            raise ValueError("Jumlah Page Fault pada filter tidak boleh negatif.")
        self._page_faults: int = page_faults

    def matches(self, record: HistoryRecord) -> bool:
        return record.total_page_faults == self._page_faults


class DateFilter(HistoryFilter):
    """Filter berdasarkan tanggal simulasi."""

    def __init__(self, target_date: date) -> None:
        if isinstance(target_date, datetime) or not isinstance(target_date, date):
            raise ValueError("Tanggal pada filter harus berupa objek date.")
        self._target_date: date = target_date

    def matches(self, record: HistoryRecord) -> bool:
        return record.simulation_date == self._target_date


class CompositeFilter(HistoryFilter):
    """Menggabungkan beberapa filter dengan logika AND."""

    def __init__(self, filters: Iterable[HistoryFilter]) -> None:
        filter_list = tuple(filters)
        if not filter_list:
            raise ValueError("CompositeFilter membutuhkan minimal satu filter.")
        if any(not isinstance(item, HistoryFilter) for item in filter_list):
            raise ValueError("Semua item pada CompositeFilter harus berupa HistoryFilter.")
        self._filters: tuple[HistoryFilter, ...] = filter_list

    @property
    def filters(self) -> tuple[HistoryFilter, ...]:
        return self._filters

    def matches(self, record: HistoryRecord) -> bool:
        # Pemanggilan polimorfik: setiap filter menjalankan matches() miliknya sendiri.
        return all(item.matches(record) for item in self._filters)
