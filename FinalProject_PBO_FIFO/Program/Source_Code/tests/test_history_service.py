"""Pengujian CRUD riwayat melalui HistoryService."""

from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from algorithms.fifo import FIFOAlgorithm
from exceptions import RecordNotFoundError, StorageError, ValidationError
from models.simulation import Simulation
from repositories.json_history_repository import JsonHistoryRepository
from services.history_service import HistoryService

SAMPLE_PAGES = (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5)


class TestHistoryService(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.history_path = Path(self.temp_dir.name) / "data" / "history.json"
        self.repository = JsonHistoryRepository(self.history_path)
        self.service = HistoryService(self.repository)
        self.result = Simulation(FIFOAlgorithm(), 3).run(SAMPLE_PAGES)

    def test_create_list_and_get_record(self) -> None:
        today = datetime.now().astimezone().date()

        first = self.service.create_record(self.result, "  Contoh   soal  ")
        second = self.service.create_record(self.result, "")

        self.assertEqual(first.id, "SIM-0001")
        self.assertEqual(first.note, "Contoh soal")
        self.assertEqual(first.total_page_hits, 3)
        self.assertEqual(first.total_page_faults, 9)
        self.assertEqual(first.simulation_date, today)
        self.assertIsNotNone(first.created_at.tzinfo)
        self.assertEqual(second.id, "SIM-0002")
        self.assertEqual(second.note, "")

        listed = self.service.list_records()
        self.assertEqual([record.id for record in listed], ["SIM-0001", "SIM-0002"])

        found = self.service.get_record("  sim-0001 ")
        self.assertEqual(found.id, "SIM-0001")
        self.assertEqual(found.note, "Contoh soal")

        fresh_service = HistoryService(JsonHistoryRepository(self.history_path))
        self.assertEqual(len(fresh_service.list_records()), 2)
        self.assertEqual(fresh_service.get_record("SIM-0002").note, "")

    def test_create_record_invalid_note_does_not_save_anything(self) -> None:
        with self.assertRaisesRegex(ValidationError, "maksimal 200"):
            self.service.create_record(self.result, "x" * 201)
        with self.assertRaises(ValidationError):
            self.service.create_record(self.result, 123)  # type: ignore[arg-type]

        self.assertEqual(self.service.list_records(), [])

    def test_get_record_not_found_and_invalid_id(self) -> None:
        with self.assertRaisesRegex(RecordNotFoundError, "SIM-9999"):
            self.service.get_record("SIM-9999")
        for raw_id in ("", "   ", None):
            with self.subTest(raw_id=raw_id):
                with self.assertRaises(ValidationError):
                    self.service.get_record(raw_id)  # type: ignore[arg-type]

    def test_update_note_persists_and_keeps_old_record_unchanged(self) -> None:
        original = self.service.create_record(self.result, "awal")

        updated = self.service.update_note(" sim-0001 ", "  catatan   baru ")

        self.assertEqual(updated.id, original.id)
        self.assertEqual(updated.note, "catatan baru")
        self.assertEqual(updated.created_at, original.created_at)
        self.assertEqual(updated.page_sequence, original.page_sequence)
        self.assertEqual(
            [step.to_dict() for step in updated.steps],
            [step.to_dict() for step in original.steps],
        )
        self.assertEqual(updated.total_page_hits, original.total_page_hits)
        self.assertEqual(updated.total_page_faults, original.total_page_faults)
        self.assertEqual(original.note, "awal")  # objek lama tidak dimutasi

        fresh_service = HistoryService(JsonHistoryRepository(self.history_path))
        self.assertEqual(fresh_service.get_record("SIM-0001").note, "catatan baru")

        cleared = self.service.update_note("SIM-0001", "   ")
        self.assertEqual(cleared.note, "")
        self.assertEqual(fresh_service.get_record("SIM-0001").note, "")

        with self.assertRaisesRegex(ValidationError, "maksimal 200"):
            self.service.update_note("SIM-0001", "y" * 201)
        self.assertEqual(fresh_service.get_record("SIM-0001").note, "")

        with self.assertRaises(RecordNotFoundError):
            self.service.update_note("SIM-9999", "tidak ada")

    def test_delete_record_persists(self) -> None:
        self.service.create_record(self.result, "pertama")
        self.service.create_record(self.result, "kedua")

        deleted = self.service.delete_record(" sim-0001 ")

        self.assertEqual(deleted.id, "SIM-0001")
        self.assertEqual(deleted.note, "pertama")
        self.assertEqual([record.id for record in self.service.list_records()], ["SIM-0002"])
        with self.assertRaises(RecordNotFoundError):
            self.service.get_record("SIM-0001")
        with self.assertRaises(RecordNotFoundError):
            self.service.delete_record("SIM-9999")
        with self.assertRaises(ValidationError):
            self.service.delete_record("  ")

        fresh_service = HistoryService(JsonHistoryRepository(self.history_path))
        self.assertEqual([record.id for record in fresh_service.list_records()], ["SIM-0002"])

    def test_storage_errors_are_propagated(self) -> None:
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history_path.write_text("{rusak", encoding="utf-8")

        with self.assertRaises(StorageError):
            self.service.list_records()
        with self.assertRaises(StorageError):
            self.service.create_record(self.result, "tidak akan tersimpan")

    def test_service_requires_repository_contract(self) -> None:
        with self.assertRaises(TypeError):
            HistoryService(object())  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
