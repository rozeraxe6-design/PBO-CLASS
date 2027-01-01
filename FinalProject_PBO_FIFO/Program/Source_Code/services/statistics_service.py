"""Service untuk menghitung statistik seluruh riwayat simulasi."""

from __future__ import annotations

from interfaces.history_repository import HistoryRepository
from models.statistics import SimulationStatistics


class StatisticsService:
    """Menghitung statistik dari seluruh riwayat yang tersimpan.

    Service ini berhubungan dengan ``HistoryRepository`` melalui kontrak
    abstrak (aggregation) sehingga selalu membaca data terbaru dari penyimpanan.
    """

    def __init__(self, repository: HistoryRepository) -> None:
        if not isinstance(repository, HistoryRepository):
            raise TypeError("Repository harus merupakan turunan dari HistoryRepository.")
        self._repository: HistoryRepository = repository

    def calculate(self) -> SimulationStatistics:
        records = self._repository.load_all()
        total_simulations = len(records)

        if total_simulations == 0:
            return SimulationStatistics(
                total_simulations=0,
                total_page_hits=0,
                total_page_faults=0,
                total_page_requests=0,
                least_fault_record=None,
                most_fault_record=None,
            )

        total_page_hits = sum(record.total_page_hits for record in records)
        total_page_faults = sum(record.total_page_faults for record in records)
        total_page_requests = sum(record.total_requests for record in records)

        # min()/max() mengembalikan riwayat pertama yang ditemui bila nilainya sama,
        # sehingga riwayat yang lebih dahulu tersimpan menjadi pemenang saat seri.
        least_fault_record = min(records, key=lambda record: record.total_page_faults)
        most_fault_record = max(records, key=lambda record: record.total_page_faults)

        return SimulationStatistics(
            total_simulations=total_simulations,
            total_page_hits=total_page_hits,
            total_page_faults=total_page_faults,
            total_page_requests=total_page_requests,
            least_fault_record=least_fault_record,
            most_fault_record=most_fault_record,
        )
