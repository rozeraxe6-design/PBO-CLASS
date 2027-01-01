"""Service untuk memvalidasi input dan menjalankan simulasi."""

from __future__ import annotations

from interfaces.page_replacement import PageReplacementAlgorithm
from models.simulation import Simulation
from models.simulation_result import SimulationResult
from validators.validators import FrameCountValidator, PageSequenceValidator


class SimulationService:
    """Mengorkestrasi alur simulasi: validasi input lalu delegasi ke model.

    Service ini berhubungan dengan objek algoritma melalui kontrak abstrak
    ``PageReplacementAlgorithm`` (aggregation), sehingga algoritma dapat
    diganti tanpa mengubah service.
    """

    def __init__(self, algorithm: PageReplacementAlgorithm) -> None:
        if not isinstance(algorithm, PageReplacementAlgorithm):
            raise TypeError("Algoritma harus merupakan turunan dari PageReplacementAlgorithm.")
        self._algorithm: PageReplacementAlgorithm = algorithm
        self._page_sequence_validator = PageSequenceValidator()
        self._frame_count_validator = FrameCountValidator()

    @property
    def algorithm_name(self) -> str:
        return self._algorithm.name

    def run(self, raw_pages: str, raw_frames: str) -> SimulationResult:
        """Memvalidasi input mentah lalu mengembalikan hasil simulasi."""
        page_sequence = self._page_sequence_validator.validate(raw_pages)
        frame_count = self._frame_count_validator.validate(raw_frames)

        simulation = Simulation(algorithm=self._algorithm, frame_count=frame_count)
        return simulation.run(page_sequence)
