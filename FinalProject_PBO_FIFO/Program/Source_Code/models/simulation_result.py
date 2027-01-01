"""Model hasil akhir sebuah simulasi page replacement."""

from __future__ import annotations

from typing import Iterable

from models.simulation_step import SimulationStep


class SimulationResult:
    """Hasil simulasi yang tidak berubah setelah dibuat.

    Seluruh ringkasan (total hit, total fault, dan rasio) dihitung dari
    langkah-langkah simulasi sehingga tidak mungkin berbeda dengan tabel.
    """

    def __init__(
        self,
        algorithm_name: str,
        frame_count: int,
        page_sequence: Iterable[int],
        steps: Iterable[SimulationStep],
    ) -> None:
        if not isinstance(algorithm_name, str) or not algorithm_name.strip():
            raise ValueError("Nama algoritma tidak boleh kosong.")
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 1:
            raise ValueError("Jumlah frame minimal 1.")

        sequence = tuple(page_sequence)
        step_list = tuple(steps)
        if not sequence:
            raise ValueError("Urutan halaman tidak boleh kosong.")
        for page in sequence:
            if isinstance(page, bool) or not isinstance(page, int) or page < 0:
                raise ValueError("Urutan halaman hanya boleh berisi bilangan bulat minimal 0.")
        if len(step_list) != len(sequence):
            raise ValueError("Jumlah langkah harus sama dengan jumlah halaman yang diminta.")

        for index, (page, step) in enumerate(zip(sequence, step_list), start=1):
            if not isinstance(step, SimulationStep):
                raise ValueError("Setiap langkah harus berupa SimulationStep.")
            if step.step_number != index:
                raise ValueError("Nomor langkah tidak berurutan.")
            if step.page != page:
                raise ValueError("Halaman pada langkah tidak sesuai dengan urutan halaman.")
            if len(step.frames) != frame_count:
                raise ValueError("Jumlah frame pada langkah tidak sesuai dengan jumlah frame simulasi.")

        hits = sum(1 for step in step_list if step.is_hit)
        faults = len(step_list) - hits

        self._algorithm_name: str = algorithm_name.strip()
        self._frame_count: int = frame_count
        self._page_sequence: tuple[int, ...] = sequence
        self._steps: tuple[SimulationStep, ...] = step_list
        self._total_page_hits: int = hits
        self._total_page_faults: int = faults

    @property
    def algorithm_name(self) -> str:
        return self._algorithm_name

    @property
    def frame_count(self) -> int:
        return self._frame_count

    @property
    def page_sequence(self) -> tuple[int, ...]:
        return self._page_sequence

    @property
    def steps(self) -> tuple[SimulationStep, ...]:
        return self._steps

    @property
    def total_requests(self) -> int:
        return len(self._page_sequence)

    @property
    def total_page_hits(self) -> int:
        return self._total_page_hits

    @property
    def total_page_faults(self) -> int:
        return self._total_page_faults

    @property
    def hit_ratio(self) -> float:
        """Persentase Page Hit terhadap seluruh permintaan halaman."""
        return (self._total_page_hits / self.total_requests) * 100.0

    @property
    def fault_ratio(self) -> float:
        """Persentase Page Fault terhadap seluruh permintaan halaman."""
        return (self._total_page_faults / self.total_requests) * 100.0
