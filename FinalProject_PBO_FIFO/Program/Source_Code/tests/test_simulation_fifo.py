"""Pengujian algoritma dan model simulasi FIFO."""

from __future__ import annotations

import unittest

from algorithms.fifo import FIFOAlgorithm
from exceptions import ValidationError
from interfaces.page_replacement import PageReplacementAlgorithm
from models.frame_manager import FrameManager
from models.memory_frame import MemoryFrame
from models.simulation import Simulation
from models.simulation_step import SimulationStep

SAMPLE_PAGES = (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5)


class NewestFrameAlgorithmStub(PageReplacementAlgorithm):
    """Algoritma tiruan untuk membuktikan Simulation bergantung pada abstraksi.

    Algoritma ini tidak dipakai aplikasi; ia hanya mengganti frame terbaru
    (bukan tertua) agar perilaku polimorfik dapat diuji.
    """

    @property
    def name(self) -> str:
        return "NEWEST-STUB"

    def select_victim(self, frame_manager: FrameManager) -> MemoryFrame:
        return frame_manager.loaded_frames[-1]


class TestFIFOSimulation(unittest.TestCase):
    def setUp(self) -> None:
        self.algorithm = FIFOAlgorithm()

    def test_sample_reference_string_has_expected_hits_faults_and_frames(self) -> None:
        result = Simulation(self.algorithm, 3).run(SAMPLE_PAGES)

        self.assertEqual(result.algorithm_name, "FIFO")
        self.assertEqual(result.frame_count, 3)
        self.assertEqual(result.page_sequence, SAMPLE_PAGES)
        self.assertEqual(result.total_requests, 12)
        self.assertEqual(result.total_page_hits, 3)
        self.assertEqual(result.total_page_faults, 9)
        self.assertAlmostEqual(result.hit_ratio, 25.0)
        self.assertAlmostEqual(result.fault_ratio, 75.0)

        expected_frames = [
            (1, None, None),
            (1, 2, None),
            (1, 2, 3),
            (4, 2, 3),
            (4, 1, 3),
            (4, 1, 2),
            (5, 1, 2),
            (5, 1, 2),
            (5, 1, 2),
            (5, 3, 2),
            (5, 3, 4),
            (5, 3, 4),
        ]
        expected_hits = [
            False, False, False, False, False, False, False,
            True, True, False, False, True,
        ]
        expected_evicted = [None, None, None, 1, 2, 3, 4, None, None, 1, 2, None]

        self.assertEqual([step.frames for step in result.steps], expected_frames)
        self.assertEqual([step.is_hit for step in result.steps], expected_hits)
        self.assertEqual([step.evicted_page for step in result.steps], expected_evicted)
        self.assertEqual([step.step_number for step in result.steps], list(range(1, 13)))
        self.assertEqual([step.page for step in result.steps], list(SAMPLE_PAGES))
        self.assertEqual(
            [step.status for step in result.steps],
            ["PAGE HIT" if hit else "PAGE FAULT" for hit in expected_hits],
        )

    def test_all_requests_are_page_faults_when_pages_always_new(self) -> None:
        result = Simulation(self.algorithm, 3).run((1, 2, 3, 4, 5, 6))

        self.assertEqual(result.total_page_hits, 0)
        self.assertEqual(result.total_page_faults, 6)
        self.assertAlmostEqual(result.hit_ratio, 0.0)
        self.assertAlmostEqual(result.fault_ratio, 100.0)
        self.assertTrue(all(not step.is_hit for step in result.steps))
        self.assertEqual(
            [step.frames for step in result.steps],
            [
                (1, None, None),
                (1, 2, None),
                (1, 2, 3),
                (4, 2, 3),
                (4, 5, 3),
                (4, 5, 6),
            ],
        )
        self.assertEqual([step.evicted_page for step in result.steps], [None, None, None, 1, 2, 3])

    def test_page_hits_do_not_change_frames_or_evict_anything(self) -> None:
        result = Simulation(self.algorithm, 2).run((1, 2, 1, 2, 1))

        self.assertEqual(result.total_page_hits, 3)
        self.assertEqual(result.total_page_faults, 2)
        self.assertAlmostEqual(result.hit_ratio, 60.0)
        self.assertAlmostEqual(result.fault_ratio, 40.0)
        self.assertTrue(all(step.evicted_page is None for step in result.steps))
        self.assertTrue(all(step.frames == (1, 2) for step in result.steps[1:]))
        self.assertEqual(
            [step.status for step in result.steps],
            ["PAGE FAULT", "PAGE FAULT", "PAGE HIT", "PAGE HIT", "PAGE HIT"],
        )

    def test_page_hit_does_not_refresh_fifo_arrival_order(self) -> None:
        # Halaman 1 di-hit pada langkah 3, tetapi tetap menjadi korban pada
        # langkah 4 karena ia yang paling awal dimuat (langkah 1).
        result = Simulation(self.algorithm, 2).run((1, 2, 1, 3))

        self.assertEqual(result.steps[2].status, "PAGE HIT")
        self.assertEqual(result.steps[3].status, "PAGE FAULT")
        self.assertEqual(result.steps[3].frames, (3, 2))
        self.assertEqual(result.steps[3].evicted_page, 1)
        self.assertEqual(result.total_page_hits, 1)
        self.assertEqual(result.total_page_faults, 3)

    def test_single_frame_only_hits_identical_consecutive_page(self) -> None:
        result = Simulation(self.algorithm, 1).run((7, 7, 8, 9, 8))

        self.assertEqual(
            [step.frames for step in result.steps],
            [(7,), (7,), (8,), (9,), (8,)],
        )
        self.assertEqual(
            [step.status for step in result.steps],
            ["PAGE FAULT", "PAGE HIT", "PAGE FAULT", "PAGE FAULT", "PAGE FAULT"],
        )
        self.assertEqual([step.evicted_page for step in result.steps], [None, None, 7, 8, 9])
        self.assertEqual(result.total_page_hits, 1)
        self.assertEqual(result.total_page_faults, 4)

        all_fault = Simulation(self.algorithm, 1).run((1, 2, 3))
        self.assertEqual(all_fault.total_page_hits, 0)
        self.assertEqual(all_fault.total_page_faults, 3)
        self.assertEqual([step.evicted_page for step in all_fault.steps], [None, 1, 2])

    def test_page_number_zero_is_valid(self) -> None:
        result = Simulation(self.algorithm, 2).run((0, 0, 1, 0))

        self.assertEqual([step.status for step in result.steps], ["PAGE FAULT", "PAGE HIT", "PAGE FAULT", "PAGE HIT"])
        self.assertEqual(result.total_page_hits, 2)
        self.assertEqual(result.total_page_faults, 2)
        self.assertTrue(all(step.evicted_page is None for step in result.steps))

    def test_rerun_resets_frame_state(self) -> None:
        simulation = Simulation(self.algorithm, 2)
        first_result = simulation.run((1, 2, 3))
        second_result = simulation.run((4, 5))

        self.assertEqual(second_result.steps[0].frames, (4, None))
        self.assertEqual(second_result.steps[1].frames, (4, 5))
        self.assertEqual(second_result.total_page_faults, 2)
        self.assertEqual(second_result.total_page_hits, 0)
        # Hasil pertama tidak boleh ikut berubah karena objek frame dipakai ulang.
        self.assertEqual(first_result.steps[2].frames, (3, 2))

    def test_algorithm_contract_is_abstract(self) -> None:
        with self.assertRaises(TypeError):
            PageReplacementAlgorithm()  # type: ignore[abstract]

    def test_simulation_is_polymorphic_through_algorithm_contract(self) -> None:
        result = Simulation(NewestFrameAlgorithmStub(), 2).run((1, 2, 3, 4))

        self.assertEqual(result.algorithm_name, "NEWEST-STUB")
        self.assertEqual(result.total_page_hits, 0)
        self.assertEqual(result.total_page_faults, 4)
        self.assertEqual(
            [step.frames for step in result.steps],
            [(1, None), (1, 2), (1, 3), (1, 4)],
        )
        self.assertEqual([step.evicted_page for step in result.steps], [None, None, 2, 3])

    def test_simulation_rejects_invalid_direct_arguments(self) -> None:
        with self.assertRaises(ValidationError):
            Simulation(self.algorithm, 0)
        with self.assertRaises(TypeError):
            Simulation(object(), 2)  # type: ignore[arg-type]

        simulation = Simulation(self.algorithm, 2)
        with self.assertRaises(ValidationError):
            simulation.run(())
        with self.assertRaises(ValidationError):
            simulation.run((1, -1))
        with self.assertRaises(ValidationError):
            simulation.run((1, "2"))  # type: ignore[arg-type]

    def test_step_serialization_round_trip_and_validation(self) -> None:
        step = Simulation(self.algorithm, 3).run((1, 2, 3, 4)).steps[3]
        restored = SimulationStep.from_dict(step.to_dict())

        self.assertEqual(restored.to_dict(), step.to_dict())
        self.assertTrue(restored.is_hit is False)
        self.assertEqual(restored.evicted_page, 1)

        invalid_data = step.to_dict()
        invalid_data["status"] = "UNKNOWN"
        with self.assertRaises(ValueError):
            SimulationStep.from_dict(invalid_data)

        with self.assertRaises(ValueError):
            SimulationStep(1, 1, (1, None), True, 2)  # hit tidak boleh menggantikan halaman


if __name__ == "__main__":
    unittest.main()
