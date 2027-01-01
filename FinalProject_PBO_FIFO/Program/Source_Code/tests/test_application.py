"""Pengujian integrasi alur CLI: ketahanan error dan alur menu utama."""

from __future__ import annotations

import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from algorithms.fifo import FIFOAlgorithm
from main import build_application
from models.simulation import Simulation
from repositories.json_history_repository import JsonHistoryRepository
from services.history_service import HistoryService
from views.console_view import ConsoleView


class TestApplicationIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.history_file = Path(self.temp_dir.name) / "data" / "history.json"

    def _run_cli(self, inputs: list[str]) -> tuple[str, int]:
        output = StringIO()
        with patch("builtins.input", side_effect=inputs) as mocked_input:
            with redirect_stdout(output):
                application = build_application(
                    history_file=self.history_file,
                    view=ConsoleView(),
                )
                application.run()
        return output.getvalue(), mocked_input.call_count

    def test_invalid_inputs_do_not_stop_program_and_valid_simulation_is_saved(self) -> None:
        inputs = [
            "9",                                         # pilihan menu tidak valid
            "1", "1, a", "3",                            # urutan halaman tidak valid
            "1", "1, 2, 3", "0",                         # jumlah frame tidak valid
            "1", "1, 2, 3, 4, 2", "3", "y", "uji integrasi",  # simulasi valid lalu simpan
            "2",                                         # lihat riwayat
            "0",                                         # keluar
        ]

        output, call_count = self._run_cli(inputs)

        self.assertEqual(call_count, len(inputs))
        self.assertIn("[ERROR] Pilihan menu tidak valid", output)
        self.assertIn("Halaman 'a' bukan bilangan bulat", output)
        self.assertIn("Jumlah frame RAM minimal 1", output)
        self.assertIn("SIMULASI PAGE REPLACEMENT FIFO", output)
        self.assertIn("PAGE HIT", output)
        self.assertIn("PAGE FAULT", output)
        self.assertIn("TOTAL PAGE HIT   : 1", output)
        self.assertIn("TOTAL PAGE FAULT : 4", output)
        self.assertIn("HIT RATIO        : 20.00%", output)
        self.assertIn("FAULT RATIO      : 80.00%", output)
        self.assertIn("Riwayat berhasil disimpan dengan ID SIM-0001", output)
        self.assertIn("RIWAYAT SIMULASI", output)
        self.assertIn("uji integrasi", output)
        self.assertIn("Terima kasih telah menggunakan aplikasi", output)

        records = JsonHistoryRepository(self.history_file).load_all()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].id, "SIM-0001")
        self.assertEqual(records[0].note, "uji integrasi")
        self.assertEqual(records[0].total_page_hits, 1)
        self.assertEqual(records[0].total_page_faults, 4)

    def test_corrupt_json_shows_error_and_program_keeps_running(self) -> None:
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        corrupt_content = '{"schema_version": 1, "records": ['
        self.history_file.write_text(corrupt_content, encoding="utf-8")

        output, call_count = self._run_cli(["2", "0"])

        self.assertEqual(call_count, 2)
        self.assertIn("[ERROR]", output)
        self.assertIn("JSON yang rusak", output)
        self.assertIn("Terima kasih telah menggunakan aplikasi", output)
        self.assertEqual(self.history_file.read_text(encoding="utf-8"), corrupt_content)

    def test_crud_filter_and_statistics_menus_work_together(self) -> None:
        service = HistoryService(JsonHistoryRepository(self.history_file))
        first = service.create_record(
            Simulation(FIFOAlgorithm(), 3).run((1, 2, 3, 4, 2)),
            "awal",
        )
        second = service.create_record(
            Simulation(FIFOAlgorithm(), 2).run((1, 2, 1, 2, 1)),
            "kedua",
        )
        self.assertEqual((first.id, second.id), ("SIM-0001", "SIM-0002"))

        inputs = [
            "7",                              # statistik
            "6", "", "2", "", "",             # filter: frame 2
            "4", "SIM-0001", "catatan baru",  # ubah catatan
            "3", "SIM-0001",                  # detail riwayat
            "5", "SIM-0002", "y",             # hapus riwayat
            "2",                              # lihat riwayat tersisa
            "0",
        ]

        output, call_count = self._run_cli(inputs)

        self.assertEqual(call_count, len(inputs))
        self.assertIn("STATISTIK SIMULASI", output)
        self.assertIn("Total simulasi", output)
        self.assertIn("HASIL PENCARIAN & FILTER", output)
        self.assertIn("SIM-0002 (2 fault)", output)
        self.assertIn("Catatan riwayat SIM-0001 berhasil diperbarui menjadi: catatan baru", output)
        self.assertIn("DETAIL RIWAYAT SIMULASI", output)
        self.assertIn("ID Riwayat      : SIM-0001", output)
        self.assertIn("catatan baru", output)
        self.assertIn("Riwayat SIM-0002 berhasil dihapus.", output)
        self.assertIn("Terima kasih telah menggunakan aplikasi", output)

        remaining = JsonHistoryRepository(self.history_file).load_all()
        self.assertEqual([record.id for record in remaining], ["SIM-0001"])
        self.assertEqual(remaining[0].note, "catatan baru")

    def test_blank_filter_shows_all_records(self) -> None:
        service = HistoryService(JsonHistoryRepository(self.history_file))
        service.create_record(Simulation(FIFOAlgorithm(), 2).run((1, 2)), "satu")
        service.create_record(Simulation(FIFOAlgorithm(), 2).run((3, 4)), "dua")

        output, _ = self._run_cli(["6", "", "", "", "", "0"])

        self.assertIn("Semua kriteria kosong; menampilkan seluruh riwayat.", output)
        self.assertIn("Jumlah ditemukan      : 2", output)


if __name__ == "__main__":
    unittest.main()
