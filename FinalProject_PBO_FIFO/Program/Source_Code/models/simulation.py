"""Objek simulasi yang menjalankan alur page replacement."""

from __future__ import annotations

from collections.abc import Iterable

from exceptions import ValidationError
from interfaces.page_replacement import PageReplacementAlgorithm
from models.frame_manager import FrameManager
from models.simulation_result import SimulationResult
from models.simulation_step import SimulationStep


class Simulation:
    """Mengatur jalannya satu sesi simulasi page replacement.

    ``Simulation`` berhubungan dengan:
    - ``FrameManager`` (komposisi): dibuat dan dimiliki untuk mengelola frame.
    - ``PageReplacementAlgorithm`` (aggregation): diterima dari luar sehingga
      algoritma apa pun yang mematuhi kontrak dapat digunakan.

    Alur pengecekan hit/fault dan pencatatan langkah berada di kelas ini,
    sedangkan pemilihan korban didelegasikan ke objek algoritma.
    """

    def __init__(self, algorithm: PageReplacementAlgorithm, frame_count: int) -> None:
        if not isinstance(algorithm, PageReplacementAlgorithm):
            raise TypeError("Algoritma harus merupakan turunan dari PageReplacementAlgorithm.")
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 1:
            raise ValidationError("Jumlah frame RAM minimal 1.")
        self._algorithm: PageReplacementAlgorithm = algorithm
        self._frame_count: int = frame_count
        self._frame_manager: FrameManager = FrameManager(frame_count)

    @property
    def algorithm_name(self) -> str:
        return self._algorithm.name

    @property
    def frame_count(self) -> int:
        return self._frame_count

    def run(self, page_sequence: Iterable[int]) -> SimulationResult:
        """Menjalankan simulasi untuk seluruh urutan halaman.

        Simulasi dapat dijalankan ulang pada objek yang sama; keadaan frame
        selalu dikosongkan terlebih dahulu agar hasil tidak terpengaruh run
        sebelumnya.
        """
        pages = tuple(page_sequence)
        if not pages:
            raise ValidationError("Urutan halaman tidak boleh kosong.")
        for page in pages:
            if isinstance(page, bool) or not isinstance(page, int) or page < 0:
                raise ValidationError("Nomor halaman harus berupa bilangan bulat minimal 0.")

        self._frame_manager.reset()
        steps: list[SimulationStep] = []

        for step_number, page in enumerate(pages, start=1):
            evicted_page: int | None = None

            if self._frame_manager.contains(page):
                # PAGE HIT: isi frame dan urutan kedatangan tidak berubah.
                is_hit = True
            elif not self._frame_manager.is_full:
                # PAGE FAULT dengan frame masih kosong: tidak ada penggantian.
                self._frame_manager.load_into_empty(page, step_number)
                is_hit = False
            else:
                # PAGE FAULT saat penuh: minta algoritma memilih frame korban.
                victim = self._algorithm.select_victim(self._frame_manager)
                evicted_page = victim.page_number
                self._frame_manager.replace(victim, page, step_number)
                is_hit = False

            steps.append(
                SimulationStep(
                    step_number=step_number,
                    page=page,
                    frames=self._frame_manager.snapshot(),
                    is_hit=is_hit,
                    evicted_page=evicted_page,
                )
            )

        return SimulationResult(
            algorithm_name=self._algorithm.name,
            frame_count=self._frame_count,
            page_sequence=pages,
            steps=steps,
        )
