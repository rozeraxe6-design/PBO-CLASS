"""Implementasi penyimpanan riwayat berbasis file JSON."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from exceptions import StorageError
from interfaces.history_repository import HistoryRepository
from models.history_record import HistoryRecord


class JsonHistoryRepository(HistoryRepository):
    """Menyimpan dan membaca riwayat dari satu file JSON.

    Karakteristik utama:
    - File yang belum ada dibuat otomatis dengan daftar riwayat kosong.
    - Struktur file memakai ``schema_version`` agar perubahan format terdeteksi.
    - Penulisan dilakukan secara atomik (file sementara lalu ``os.replace``).
    - File yang rusak tidak pernah ditimpa; operasi melempar ``StorageError``.
    """

    SCHEMA_VERSION = 1
    _ID_PATTERN = re.compile(r"^SIM-([0-9]+)$")

    def __init__(self, file_path: str | Path) -> None:
        self._file_path: Path = Path(file_path)

    @property
    def file_path(self) -> Path:
        return self._file_path

    def load_all(self) -> list[HistoryRecord]:
        if not self._file_path.exists():
            self._write_records([])
            return []

        try:
            raw_text = self._file_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            # File mungkin dihapus di antara pengecekan dan pembacaan.
            self._write_records([])
            return []
        except UnicodeDecodeError as exc:
            raise StorageError(
                f"File riwayat '{self._file_path}' bukan teks UTF-8 yang valid."
            ) from exc
        except OSError as exc:
            raise StorageError(
                f"Gagal membaca file riwayat '{self._file_path}': {exc}"
            ) from exc

        if not raw_text.strip():
            raise StorageError(
                f"File riwayat '{self._file_path}' kosong atau rusak. "
                "File tidak ditimpa agar data tidak hilang."
            )

        try:
            payload: Any = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise StorageError(
                f"File riwayat '{self._file_path}' berisi JSON yang rusak "
                f"(baris {exc.lineno}, kolom {exc.colno}). "
                "File tidak ditimpa; perbaiki atau pulihkan file tersebut."
            ) from exc

        if not isinstance(payload, dict):
            raise StorageError(
                "Struktur file riwayat tidak valid: akar file harus berupa objek JSON."
            )

        version = payload.get("schema_version")
        if version != self.SCHEMA_VERSION:
            raise StorageError(
                f"Versi skema file riwayat tidak didukung: {version!r} "
                f"(diharapkan {self.SCHEMA_VERSION})."
            )

        raw_records = payload.get("records")
        if not isinstance(raw_records, list):
            raise StorageError(
                "Struktur file riwayat tidak valid: field 'records' harus berupa daftar."
            )

        records: list[HistoryRecord] = []
        seen_ids: set[str] = set()
        for index, item in enumerate(raw_records, start=1):
            try:
                record = HistoryRecord.from_dict(item)
            except (KeyError, TypeError, ValueError) as exc:
                raise StorageError(f"Data riwayat ke-{index} tidak valid: {exc}") from exc
            if record.id in seen_ids:
                raise StorageError(f"Data riwayat rusak: ID '{record.id}' muncul lebih dari sekali.")
            seen_ids.add(record.id)
            records.append(record)
        return records

    def find_by_id(self, record_id: str) -> HistoryRecord | None:
        for record in self.load_all():
            if record.id == record_id:
                return record
        return None

    def next_id(self) -> str:
        highest_number = 0
        for record in self.load_all():
            match = self._ID_PATTERN.fullmatch(record.id)
            if match:
                highest_number = max(highest_number, int(match.group(1)))
        return f"SIM-{highest_number + 1:04d}"

    def add(self, record: HistoryRecord) -> None:
        if not isinstance(record, HistoryRecord):
            raise TypeError("Yang dapat ditambahkan ke riwayat hanya objek HistoryRecord.")
        records = self.load_all()
        if any(existing.id == record.id for existing in records):
            raise StorageError(f"Riwayat dengan ID '{record.id}' sudah ada.")
        records.append(record)
        self._write_records(records)

    def update(self, record: HistoryRecord) -> bool:
        if not isinstance(record, HistoryRecord):
            raise TypeError("Yang dapat diperbarui di riwayat hanya objek HistoryRecord.")
        records = self.load_all()
        for index, existing in enumerate(records):
            if existing.id == record.id:
                records[index] = record
                self._write_records(records)
                return True
        return False

    def delete(self, record_id: str) -> bool:
        records = self.load_all()
        remaining = [record for record in records if record.id != record_id]
        if len(remaining) == len(records):
            return False
        self._write_records(remaining)
        return True

    def _write_records(self, records: list[HistoryRecord]) -> None:
        """Menulis seluruh riwayat secara atomik ke file JSON."""
        payload = {
            "schema_version": self.SCHEMA_VERSION,
            "records": [record.to_dict() for record in records],
        }
        temp_path = self._file_path.with_name(self._file_path.name + ".tmp")

        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with temp_path.open("w", encoding="utf-8") as temp_file:
                json.dump(payload, temp_file, ensure_ascii=False, indent=2)
                temp_file.write("\n")
                temp_file.flush()
                os.fsync(temp_file.fileno())
            os.replace(temp_path, self._file_path)
        except (OSError, TypeError, ValueError) as exc:
            try:
                if temp_path.exists():
                    temp_path.unlink()
            except OSError:
                pass
            raise StorageError(
                f"Gagal menyimpan data riwayat ke '{self._file_path}': {exc}"
            ) from exc
