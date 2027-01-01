"""Pengujian pencarian, filter, dan statistik riwayat."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from algorithms.fifo import FIFOAlgorithm
from exceptions import ValidationError
from filters.history_filters import (
    CompositeFilter,
    DateFilter,
    FrameCountFilter,
    HistoryFilter,
    IdFilter,
    PageFaultCountFilter,
)
from models.history_record import HistoryRecord
from models.simulation import Simulation
from repositories.json_history_repository import JsonHistoryRepository
from services.history_service import HistoryService
from services.statistics_service import StatisticsService

WIB = timezone(timedelta(hours=7))
SAMPLE_PAGES = (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5)


def make_result(pages: tuple[int, ...], frames: int):
    return Simulation(FIFOAlgorithm(), frames).run(pages)


class TestHistoryFiltersAndStatistics(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.base_path = Path(self.temp_dir.name)
        self.history_path = self.base_path / "data" / "history.json"
        self.repository = JsonHistoryRepository(self.history_path)

        # SIM-0001: 3 hit, 9 fault, 12 permintaan, frame 3, 10-01-2026
        self.record_a = HistoryRecord(
            "SIM-0001",
            datetime(2026, 1, 10, 9, 0, 0, tzinfo=WIB),
            make_result(SAMPLE_PAGES, 3),
            "contoh soal",
        )
        # SIM-0002: 0 hit, 3 fault, 3 permintaan, frame 3, 11-01-2026
        self.record_b = HistoryRecord(
            "SIM-0002",
            datetime(2026, 1, 11, 10, 0, 0, tzinfo=WIB),
            make_result((1, 2, 3), 3),
            "tiga halaman",
        )
        # SIM-0003: 3 hit, 2 fault, 5 permintaan, frame 2, 12-01-2026
        self.record_c = HistoryRecord(
            "SIM-0003",
            datetime(2026, 1, 12, 11, 0, 0, tzinfo=WIB),
            make_result((1, 2, 1, 2, 1), 2),
            "banyak hit",
        )
        for record in (self.record_a, self.record_b, self.record_c):
            self.repository.add(record)

        self.service = HistoryService(self.repository)
        self.stats_service = StatisticsService(self.repository)

    def _ids(self, records: list[HistoryRecord]) -> list[str]:
        return [record.id for record in records]

    # ------------------------------------------------------------ objek filter
    def test_filter_contract_and_individual_filters(self) -> None:
        records = self.repository.load_all()

        id_filter = IdFilter(" sim-0002 ")
        self.assertIsInstance(id_filter, HistoryFilter)
        self.assertEqual(self._ids(id_filter.apply(records)), ["SIM-0002"])

        self.assertEqual(self._ids(FrameCountFilter(3).apply(records)), ["SIM-0001", "SIM-0002"])
        self.assertEqual(self._ids(FrameCountFilter(2).apply(records)), ["SIM-0003"])
        self.assertEqual(self._ids(PageFaultCountFilter(9).apply(records)), ["SIM-0001"])
        self.assertEqual(self._ids(PageFaultCountFilter(0).apply(records)), [])
        self.assertEqual(self._ids(DateFilter(date(2026, 1, 11)).apply(records)), ["SIM-0002"])
        self.assertEqual(self._ids(IdFilter("SIM-9999").apply(records)), [])

        with self.assertRaises(TypeError):
            HistoryFilter()  # type: ignore[abstract]

    def test_composite_filter_uses_and_logic(self) -> None:
        records = self.repository.load_all()
        composite = CompositeFilter([FrameCountFilter(3), PageFaultCountFilter(3)])

        self.assertEqual(self._ids(composite.apply(records)), ["SIM-0002"])
        self.assertEqual(len(composite.filters), 2)

        combined_all = CompositeFilter(
            [
                IdFilter("SIM-0002"),
                FrameCountFilter(3),
                PageFaultCountFilter(3),
                DateFilter(date(2026, 1, 11)),
            ]
        )
        self.assertEqual(self._ids(combined_all.apply(records)), ["SIM-0002"])

        with self.assertRaises(ValueError):
            CompositeFilter([])
        with self.assertRaises(ValueError):
            CompositeFilter([FrameCountFilter(3), "bukan filter"])  # type: ignore[list-item]

    def test_filter_objects_validate_arguments(self) -> None:
        with self.assertRaises(ValueError):
            IdFilter("   ")
        with self.assertRaises(ValueError):
            FrameCountFilter(0)
        with self.assertRaises(ValueError):
            FrameCountFilter(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            PageFaultCountFilter(-1)
        with self.assertRaises(ValueError):
            DateFilter(datetime(2026, 1, 11, 10, 0))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            DateFilter("2026-01-11")  # type: ignore[arg-type]

    # ------------------------------------------------------------ service filter
    def test_filter_by_id(self) -> None:
        self.assertEqual(self._ids(self.service.filter_records(record_id="sim-0003")), ["SIM-0003"])
        self.assertEqual(self._ids(self.service.filter_records(record_id=" SIM-0001 ")), ["SIM-0001"])
        self.assertEqual(self.service.filter_records(record_id="SIM-9999"), [])

    def test_filter_by_frame_count_and_page_faults(self) -> None:
        self.assertEqual(self._ids(self.service.filter_records(frame_count="3")), ["SIM-0001", "SIM-0002"])
        self.assertEqual(self._ids(self.service.filter_records(frame_count="2")), ["SIM-0003"])
        self.assertEqual(self._ids(self.service.filter_records(page_faults="2")), ["SIM-0003"])
        self.assertEqual(self._ids(self.service.filter_records(page_faults="0")), [])
        self.assertEqual(
            self._ids(self.service.filter_records(frame_count="3", page_faults="3")),
            ["SIM-0002"],
        )

    def test_filter_by_date_in_both_supported_formats(self) -> None:
        self.assertEqual(self._ids(self.service.filter_records(date_text="11-01-2026")), ["SIM-0002"])
        self.assertEqual(self._ids(self.service.filter_records(date_text="2026-01-12")), ["SIM-0003"])
        self.assertEqual(self._ids(self.service.filter_records(date_text="10-01-2026")), ["SIM-0001"])
        self.assertEqual(self.service.filter_records(date_text="01-01-2020"), [])

    def test_filter_combination_and_blank_criteria(self) -> None:
        combined = self.service.filter_records(
            record_id="SIM-0002",
            frame_count="3",
            page_faults="3",
            date_text="11-01-2026",
        )
        self.assertEqual(self._ids(combined), ["SIM-0002"])

        mismatch = self.service.filter_records(
            record_id="SIM-0002",
            frame_count="2",
            page_faults="3",
            date_text="11-01-2026",
        )
        self.assertEqual(mismatch, [])

        self.assertEqual(
            self._ids(self.service.filter_records()),
            ["SIM-0001", "SIM-0002", "SIM-0003"],
        )
        self.assertEqual(
            self._ids(self.service.filter_records(record_id="  ", frame_count=" ", page_faults="", date_text=" ")),
            ["SIM-0001", "SIM-0002", "SIM-0003"],
        )

    def test_invalid_filter_criteria_raise_validation_error(self) -> None:
        invalid_criteria = [
            {"frame_count": "0"},
            {"frame_count": "abc"},
            {"page_faults": "-1"},
            {"page_faults": "abc"},
            {"date_text": "31-02-2026"},
            {"date_text": "abc"},
            {"frame_count": "3", "page_faults": "-2"},
        ]
        for criteria in invalid_criteria:
            with self.subTest(criteria=criteria):
                with self.assertRaises(ValidationError):
                    self.service.filter_records(**criteria)

    # ------------------------------------------------------------ statistik
    def test_statistics_for_three_records(self) -> None:
        statistics = self.stats_service.calculate()

        self.assertEqual(statistics.total_simulations, 3)
        self.assertEqual(statistics.total_page_hits, 6)
        self.assertEqual(statistics.total_page_faults, 14)
        self.assertEqual(statistics.total_page_requests, 20)
        self.assertAlmostEqual(statistics.average_page_hits, 2.0)
        self.assertAlmostEqual(statistics.average_page_faults, 14 / 3)
        self.assertAlmostEqual(statistics.hit_success_percentage, 30.0)
        self.assertEqual(statistics.least_fault_record.id, "SIM-0003")  # type: ignore[union-attr]
        self.assertEqual(statistics.least_fault_record.total_page_faults, 2)  # type: ignore[union-attr]
        self.assertEqual(statistics.most_fault_record.id, "SIM-0001")  # type: ignore[union-attr]
        self.assertEqual(statistics.most_fault_record.total_page_faults, 9)  # type: ignore[union-attr]

    def test_statistics_for_empty_history(self) -> None:
        empty_repository = JsonHistoryRepository(self.base_path / "empty" / "history.json")
        statistics = StatisticsService(empty_repository).calculate()

        self.assertEqual(statistics.total_simulations, 0)
        self.assertEqual(statistics.total_page_hits, 0)
        self.assertEqual(statistics.total_page_faults, 0)
        self.assertAlmostEqual(statistics.average_page_hits, 0.0)
        self.assertAlmostEqual(statistics.average_page_faults, 0.0)
        self.assertAlmostEqual(statistics.hit_success_percentage, 0.0)
        self.assertIsNone(statistics.least_fault_record)
        self.assertIsNone(statistics.most_fault_record)

    def test_statistics_tie_chooses_earliest_stored_record(self) -> None:
        tie_repository = JsonHistoryRepository(self.base_path / "tie" / "history.json")
        now = datetime(2026, 1, 20, 8, 0, 0, tzinfo=WIB)
        fixtures = [
            ("SIM-0001", (1, 2, 3), 3),        # 3 fault
            ("SIM-0002", (1, 2, 1, 2, 1), 2),  # 2 fault (pertama dengan 2 fault)
            ("SIM-0003", (1, 2, 1, 2, 1), 2),  # 2 fault
            ("SIM-0004", (1, 2, 3), 3),        # 3 fault
        ]
        for index, (record_id, pages, frames) in enumerate(fixtures):
            tie_repository.add(
                HistoryRecord(
                    record_id,
                    now + timedelta(minutes=index),
                    make_result(pages, frames),
                    "",
                )
            )

        statistics = StatisticsService(tie_repository).calculate()

        self.assertEqual(statistics.total_simulations, 4)
        self.assertEqual(statistics.total_page_hits, 6)
        self.assertEqual(statistics.total_page_faults, 10)
        self.assertEqual(statistics.total_page_requests, 16)
        self.assertAlmostEqual(statistics.hit_success_percentage, 37.5)
        self.assertEqual(statistics.least_fault_record.id, "SIM-0002")  # type: ignore[union-attr]
        self.assertEqual(statistics.most_fault_record.id, "SIM-0001")  # type: ignore[union-attr]

    def test_statistics_service_rejects_non_repository(self) -> None:
        with self.assertRaises(TypeError):
            StatisticsService(object())  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
