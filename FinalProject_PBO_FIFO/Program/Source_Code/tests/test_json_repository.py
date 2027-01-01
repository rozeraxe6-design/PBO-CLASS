"""Pengujian penyimpanan JSON: file hilang, rusak, gagal tulis, dan round-trip."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from algorithms.fifo import FIFOAlgorithm
from exceptions import StorageError
from models.history_record import HistoryRecord
from models.simulation import Simulation
from repositories.json_history_repository import JsonHistoryRepository

WIB = timezone(timedelta(hours=7))
FIXED_TIME = datetime(2026, 1, 15, 10, 30, 0, tzinfo=WIB)


def make_result(pages: tuple[int, ...] = (1, 2, 3, 4, 1), frames: int = 2):
    return Simulation(FIFOAlgorithm(), frames).run(pages)


def make_record(
    record_id: str = "SIM-0001",
    note: str = "",
    created_at: datetime | None = None,
    pages: tuple[int, ...] = (1, 2, 3, 4, 1),
    frames: int = 2,
) -> HistoryRecord:
    return HistoryRecord(
        record_id=record_id,
        created_at=created_at or FIXED_TIME,
        result=make_result(pages, frames),
        note=note,
    )


class TestJsonHistoryRepository(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.base_path = Path(self.temp_dir.name)
        self.history_path = self.base_path / "data" / "history.json"
        self.repository = JsonHistoryRepository(self.history_path)

    def _write_raw(self, content: str) -> None:
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history_path.write_text(content, encoding="utf-8")

    def test_missing_file_is_created_automatically(self) -> None:
        self.assertFalse(self.history_path.exists())

        records = self.repository.load_all()

        self.assertEqual(records, [])
        self.assertTrue(self.history_path.exists())
        payload = json.loads(self.history_path.read_text(encoding="utf-8"))
        self.assertEqual(payload, {"schema_version": 1, "records": []})
        self.assertEqual(self.repository.next_id(), "SIM-0001")

    def test_add_and_reload_round_trip(self) -> None:
        record = make_record(
            note="Catatan uji",
            pages=(1, 2, 3, 4, 2),
            frames=3,
        )
        self.repository.add(record)

        fresh_repository = JsonHistoryRepository(self.history_path)
        loaded = fresh_repository.load_all()

        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].to_dict(), record.to_dict())
        self.assertEqual(loaded[0].id, "SIM-0001")
        self.assertEqual(loaded[0].note, "Catatan uji")
        self.assertEqual(loaded[0].created_at, FIXED_TIME)
        self.assertEqual(loaded[0].total_page_hits, 1)
        self.assertEqual(loaded[0].total_page_faults, 4)
        self.assertEqual(loaded[0].steps[3].evicted_page, 1)
        self.assertEqual(loaded[0].steps[3].frames, (4, 2, 3))

        found = fresh_repository.find_by_id("SIM-0001")
        self.assertIsNotNone(found)
        self.assertEqual(found.to_dict(), record.to_dict())  # type: ignore[union-attr]
        self.assertIsNone(fresh_repository.find_by_id("SIM-9999"))

        on_disk = json.loads(self.history_path.read_text(encoding="utf-8"))
        self.assertEqual(on_disk["schema_version"], 1)
        self.assertEqual(len(on_disk["records"]), 1)
        self.assertEqual(on_disk["records"][0]["id"], "SIM-0001")

    def test_next_id_add_update_delete_persist_across_instances(self) -> None:
        first = make_record(record_id=self.repository.next_id(), note="awal")
        self.assertEqual(first.id, "SIM-0001")
        self.repository.add(first)

        second = make_record(record_id=self.repository.next_id(), note="kedua")
        self.assertEqual(second.id, "SIM-0002")
        self.repository.add(second)
        self.assertEqual(self.repository.next_id(), "SIM-0003")

        updated = first.with_note("catatan diperbarui")
        self.assertTrue(self.repository.update(updated))
        self.assertFalse(self.repository.update(make_record(record_id="SIM-9999")))

        fresh_repository = JsonHistoryRepository(self.history_path)
        self.assertEqual(fresh_repository.find_by_id("SIM-0001").note, "catatan diperbarui")  # type: ignore[union-attr]

        self.assertTrue(fresh_repository.delete("SIM-0002"))
        self.assertFalse(fresh_repository.delete("SIM-0002"))
        self.assertEqual([record.id for record in fresh_repository.load_all()], ["SIM-0001"])

        with self.assertRaises(StorageError):
            fresh_repository.add(make_record(record_id="SIM-0001"))

    def test_corrupt_json_is_reported_and_never_overwritten(self) -> None:
        corrupt_text = '{"schema_version": 1, "records": ['
        self._write_raw(corrupt_text)

        with self.assertRaisesRegex(StorageError, "JSON yang rusak"):
            self.repository.load_all()
        self.assertEqual(self.history_path.read_text(encoding="utf-8"), corrupt_text)

        with self.assertRaises(StorageError):
            self.repository.add(make_record())
        self.assertEqual(self.history_path.read_text(encoding="utf-8"), corrupt_text)

    def test_invalid_structure_variants_raise_storage_error_without_overwrite(self) -> None:
        valid_record = make_record(record_id="SIM-0001").to_dict()
        duplicate_records = [valid_record, dict(valid_record)]
        inconsistent_totals = dict(valid_record)
        inconsistent_totals["total_page_faults"] = valid_record["total_page_faults"] + 1
        invalid_step = dict(valid_record)
        invalid_step["steps"] = [dict(valid_record["steps"][0], status="UNKNOWN")]

        variants = {
            "kosong": "",
            "akar_bukan_objek": "[]",
            "versi_salah": json.dumps({"schema_version": 2, "records": []}),
            "records_bukan_daftar": json.dumps({"schema_version": 1, "records": {}}),
            "records_hilang": json.dumps({"schema_version": 1}),
            "record_tidak_lengkap": json.dumps(
                {"schema_version": 1, "records": [{"id": "SIM-0001"}]}
            ),
            "id_duplikat": json.dumps({"schema_version": 1, "records": duplicate_records}),
            "total_tidak_konsisten": json.dumps({"schema_version": 1, "records": [inconsistent_totals]}),
            "status_langkah_salah": json.dumps({"schema_version": 1, "records": [invalid_step]}),
        }

        for name, content in variants.items():
            with self.subTest(name=name):
                self._write_raw(content)
                with self.assertRaises(StorageError):
                    self.repository.load_all()
                self.assertEqual(self.history_path.read_text(encoding="utf-8"), content)

    def test_write_failure_when_parent_path_is_a_file(self) -> None:
        blocker = self.base_path / "blocker"
        blocker.write_text("bukan folder", encoding="utf-8")
        repository = JsonHistoryRepository(blocker / "history.json")

        with self.assertRaisesRegex(StorageError, "Gagal menyimpan"):
            repository.load_all()

    def test_read_failure_when_history_path_is_a_directory(self) -> None:
        directory_path = self.base_path / "history.json"
        directory_path.mkdir()
        repository = JsonHistoryRepository(directory_path)

        with self.assertRaisesRegex(StorageError, "Gagal membaca"):
            repository.load_all()


if __name__ == "__main__":
    unittest.main()
