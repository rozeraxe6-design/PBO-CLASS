"""Titik masuk aplikasi Simulasi Page Replacement FIFO.

Jalankan dari folder Program/Source_Code:
    python main.py
"""

from __future__ import annotations

from pathlib import Path

from algorithms.fifo import FIFOAlgorithm
from repositories.json_history_repository import JsonHistoryRepository
from services.history_service import HistoryService
from services.simulation_service import SimulationService
from services.statistics_service import StatisticsService
from views.application import Application
from views.console_view import ConsoleView

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_HISTORY_FILE = BASE_DIR / "data" / "history.json"


def build_application(
    history_file: Path | None = None,
    view: ConsoleView | None = None,
) -> Application:
    """Merakit seluruh dependensi aplikasi (composition root).

    Parameter opsional berguna untuk pengujian agar dapat memakai file
    riwayat sementara tanpa menyentuh data asli.
    """
    target_history_file = history_file if history_file is not None else DEFAULT_HISTORY_FILE
    console_view = view if view is not None else ConsoleView()

    repository = JsonHistoryRepository(target_history_file)
    algorithm = FIFOAlgorithm()

    simulation_service = SimulationService(algorithm)
    history_service = HistoryService(repository)
    statistics_service = StatisticsService(repository)

    return Application(
        simulation_service=simulation_service,
        history_service=history_service,
        statistics_service=statistics_service,
        view=console_view,
    )


def main() -> int:
    """Menjalankan aplikasi dan menangani penghentian dari keyboard/EOF."""
    view = ConsoleView()
    try:
        application = build_application(view=view)
        application.run()
    except KeyboardInterrupt:
        print("\n[INFO] Program dihentikan oleh pengguna (Ctrl+C).")
    except EOFError:
        print("\n[INFO] Input berakhir. Program dihentikan.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
