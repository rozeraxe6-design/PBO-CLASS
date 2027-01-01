"""Model ringkasan statistik seluruh riwayat simulasi."""

from __future__ import annotations

from models.history_record import HistoryRecord


class SimulationStatistics:
    """Nilai statistik yang tidak berubah setelah dihitung.

    Menyimpan total agregat dan referensi riwayat dengan Page Fault paling
    sedikit/terbanyak. Rata-rata dan persentase disediakan sebagai properti
    turunan agar selalu konsisten dengan totalnya.
    """

    def __init__(
        self,
        total_simulations: int,
        total_page_hits: int,
        total_page_faults: int,
        total_page_requests: int,
        least_fault_record: HistoryRecord | None,
        most_fault_record: HistoryRecord | None,
    ) -> None:
        integer_values = {
            "Total simulasi": total_simulations,
            "Total Page Hit": total_page_hits,
            "Total Page Fault": total_page_faults,
            "Total permintaan halaman": total_page_requests,
        }
        for label, value in integer_values.items():
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{label} harus bilangan bulat minimal 0.")

        if total_page_hits + total_page_faults != total_page_requests:
            raise ValueError("Total Page Hit + Page Fault harus sama dengan total permintaan halaman.")

        if total_simulations == 0:
            if total_page_requests != 0 or least_fault_record is not None or most_fault_record is not None:
                raise ValueError("Statistik riwayat kosong tidak boleh memiliki total atau riwayat.")
        else:
            if total_page_requests == 0:
                raise ValueError("Riwayat yang tidak kosong harus memiliki permintaan halaman.")
            if not isinstance(least_fault_record, HistoryRecord) or not isinstance(most_fault_record, HistoryRecord):
                raise ValueError("Riwayat fault terkecil dan terbesar wajib diisi.")

        self._total_simulations: int = total_simulations
        self._total_page_hits: int = total_page_hits
        self._total_page_faults: int = total_page_faults
        self._total_page_requests: int = total_page_requests
        self._least_fault_record: HistoryRecord | None = least_fault_record
        self._most_fault_record: HistoryRecord | None = most_fault_record

    @property
    def total_simulations(self) -> int:
        return self._total_simulations

    @property
    def total_page_hits(self) -> int:
        return self._total_page_hits

    @property
    def total_page_faults(self) -> int:
        return self._total_page_faults

    @property
    def total_page_requests(self) -> int:
        return self._total_page_requests

    @property
    def least_fault_record(self) -> HistoryRecord | None:
        return self._least_fault_record

    @property
    def most_fault_record(self) -> HistoryRecord | None:
        return self._most_fault_record

    @property
    def average_page_hits(self) -> float:
        """Rata-rata jumlah Page Hit per simulasi."""
        if self._total_simulations == 0:
            return 0.0
        return self._total_page_hits / self._total_simulations

    @property
    def average_page_faults(self) -> float:
        """Rata-rata jumlah Page Fault per simulasi."""
        if self._total_simulations == 0:
            return 0.0
        return self._total_page_faults / self._total_simulations

    @property
    def hit_success_percentage(self) -> float:
        """Persentase keberhasilan Page Hit dari seluruh permintaan halaman."""
        if self._total_page_requests == 0:
            return 0.0
        return (self._total_page_hits / self._total_page_requests) * 100.0
