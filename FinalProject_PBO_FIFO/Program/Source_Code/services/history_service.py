"""Service untuk CRUD, pencarian, dan filter riwayat simulasi."""

from __future__ import annotations

from datetime import datetime

from exceptions import RecordNotFoundError, ValidationError
from filters.history_filters import (
    CompositeFilter,
    DateFilter,
    FrameCountFilter,
    HistoryFilter,
    IdFilter,
    PageFaultCountFilter,
)
from interfaces.history_repository import HistoryRepository
from models.history_record import HistoryRecord
from models.simulation_result import SimulationResult
from validators.validators import (
    DateValidator,
    FrameCountValidator,
    NoteValidator,
    PageFaultCountValidator,
)


class HistoryService:
    """Logika bisnis riwayat: tambah, baca, ubah catatan, hapus, cari/filter.

    Service berhubungan dengan ``HistoryRepository`` melalui kontrak abstrak
    (aggregation) dan memvalidasi seluruh input yang akan disimpan.
    """

    def __init__(self, repository: HistoryRepository) -> None:
        if not isinstance(repository, HistoryRepository):
            raise TypeError("Repository harus merupakan turunan dari HistoryRepository.")
        self._repository: HistoryRepository = repository
        self._note_validator = NoteValidator()
        self._frame_count_validator = FrameCountValidator()
        self._page_fault_count_validator = PageFaultCountValidator()
        self._date_validator = DateValidator()

    @staticmethod
    def _normalize_id(raw_id: str) -> str:
        if not isinstance(raw_id, str) or not raw_id.strip():
            raise ValidationError("ID riwayat tidak boleh kosong.")
        return raw_id.strip().upper()

    def list_records(self) -> list[HistoryRecord]:
        """Mengembalikan seluruh riwayat yang tersimpan."""
        return self._repository.load_all()

    def get_record(self, record_id: str) -> HistoryRecord:
        """Mengambil satu riwayat; melempar RecordNotFoundError jika tidak ada."""
        normalized_id = self._normalize_id(record_id)
        record = self._repository.find_by_id(normalized_id)
        if record is None:
            raise RecordNotFoundError(f"Riwayat dengan ID '{normalized_id}' tidak ditemukan.")
        return record

    def create_record(self, result: SimulationResult, raw_note: str = "") -> HistoryRecord:
        """Membuat dan menyimpan riwayat baru dari hasil simulasi."""
        if not isinstance(result, SimulationResult):
            raise TypeError("Riwayat hanya dapat dibuat dari objek SimulationResult.")
        note = self._note_validator.validate(raw_note)
        record_id = self._repository.next_id()
        # Presisi detik dipakai agar waktu yang tersimpan di JSON sama persis
        # dengan objek yang dikembalikan ke pemanggil.
        created_at = datetime.now().astimezone().replace(microsecond=0)
        record = HistoryRecord(
            record_id=record_id,
            created_at=created_at,
            result=result,
            note=note,
        )
        self._repository.add(record)
        return record

    def update_note(self, record_id: str, raw_note: str) -> HistoryRecord:
        """Mengubah catatan riwayat tanpa mengubah hasil simulasinya."""
        current_record = self.get_record(record_id)
        note = self._note_validator.validate(raw_note)
        updated_record = current_record.with_note(note)
        if not self._repository.update(updated_record):
            raise RecordNotFoundError(f"Riwayat dengan ID '{current_record.id}' tidak ditemukan.")
        return updated_record

    def delete_record(self, record_id: str) -> HistoryRecord:
        """Menghapus riwayat dan mengembalikan data yang dihapus."""
        record = self.get_record(record_id)
        if not self._repository.delete(record.id):
            raise RecordNotFoundError(f"Riwayat dengan ID '{record.id}' tidak ditemukan.")
        return record

    def filter_records(
        self,
        record_id: str = "",
        frame_count: str = "",
        page_faults: str = "",
        date_text: str = "",
    ) -> list[HistoryRecord]:
        """Mencari/menyaring riwayat berdasarkan satu atau beberapa kriteria.

        Kriteria yang tidak kosong digabung dengan logika AND. Jika semuanya
        kosong, seluruh riwayat dikembalikan. Pencarian ID tidak peka huruf
        besar/kecil.
        """
        filters: list[HistoryFilter] = []

        if isinstance(record_id, str) and record_id.strip():
            filters.append(IdFilter(record_id))

        if isinstance(frame_count, str) and frame_count.strip():
            parsed_frame_count = self._frame_count_validator.validate(frame_count)
            filters.append(FrameCountFilter(parsed_frame_count))

        if isinstance(page_faults, str) and page_faults.strip():
            parsed_page_faults = self._page_fault_count_validator.validate(page_faults)
            filters.append(PageFaultCountFilter(parsed_page_faults))

        if isinstance(date_text, str) and date_text.strip():
            parsed_date = self._date_validator.validate(date_text)
            filters.append(DateFilter(parsed_date))

        records = self._repository.load_all()
        if not filters:
            return records

        # CompositeFilter memanggil matches() secara polimorfik pada tiap filter.
        return CompositeFilter(filters).apply(records)
