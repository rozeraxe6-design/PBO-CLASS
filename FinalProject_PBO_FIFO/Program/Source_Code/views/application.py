"""Pengendali menu utama aplikasi CLI."""

from __future__ import annotations

from collections.abc import Callable

from exceptions import AppError
from models.history_record import HistoryRecord
from services.history_service import HistoryService
from services.simulation_service import SimulationService
from services.statistics_service import StatisticsService
from views.console_view import ConsoleView


class Application:
    """Mengatur interaksi menu, memanggil service, dan menangani error.

    Seluruh operasi dibungkus penanganan error di :meth:`run` sehingga satu
    kesalahan input atau penyimpanan tidak menghentikan aplikasi.
    """

    def __init__(
        self,
        simulation_service: SimulationService,
        history_service: HistoryService,
        statistics_service: StatisticsService,
        view: ConsoleView,
    ) -> None:
        self._simulation_service = simulation_service
        self._history_service = history_service
        self._statistics_service = statistics_service
        self._view = view

    def run(self) -> None:
        """Menjalankan perulangan menu utama sampai pengguna memilih keluar."""
        actions: dict[str, Callable[[], None]] = {
            "1": self._run_simulation,
            "2": self._show_history,
            "3": self._show_history_detail,
            "4": self._update_history_note,
            "5": self._delete_history,
            "6": self._search_history,
            "7": self._show_statistics,
        }

        while True:
            self._view.show_main_menu()
            choice = self._view.ask_menu_choice()

            if choice == "0":
                self._view.show_info("Terima kasih telah menggunakan aplikasi. Program selesai.")
                return

            action = actions.get(choice)
            if action is None:
                self._view.show_error("Pilihan menu tidak valid. Masukkan angka 0-7.")
                continue

            try:
                action()
            except AppError as error:
                # Error yang sudah diperkirakan: tampilkan pesan dan lanjut ke menu.
                self._view.show_error(str(error))
            except Exception as error:  # pragma: no cover - jaring pengaman terakhir
                # Error tak terduga tetap tidak boleh menghentikan program.
                self._view.show_error(f"Terjadi kesalahan tidak terduga: {error}")

    # ------------------------------------------------------------ menu 1
    def _run_simulation(self) -> None:
        raw_pages = self._view.ask("Urutan halaman CPU: ")
        raw_frames = self._view.ask("Jumlah frame RAM   : ")

        result = self._simulation_service.run(raw_pages, raw_frames)

        metadata = [
            ("Urutan halaman", ", ".join(str(page) for page in result.page_sequence)),
            ("Jumlah frame", str(result.frame_count)),
        ]
        self._view.render_simulation(result, "SIMULASI PAGE REPLACEMENT FIFO", metadata)

        if not self._view.ask_yes_no("Simpan hasil simulasi ke riwayat?"):
            self._view.show_info("Hasil simulasi tidak disimpan.")
            return

        raw_note = self._view.ask("Catatan riwayat (opsional, kosongkan jika tidak ada): ")
        record = self._history_service.create_record(result, raw_note)
        self._view.show_info(f"Riwayat berhasil disimpan dengan ID {record.id}.")

    # ------------------------------------------------------------ menu 2
    def _show_history(self) -> None:
        records = self._history_service.list_records()
        self._view.show_history_list(
            records,
            title="RIWAYAT SIMULASI",
            empty_message="Belum ada riwayat simulasi.",
            summary_label="Total riwayat",
        )

    # ------------------------------------------------------------ menu 3
    def _show_history_detail(self) -> None:
        raw_id = self._view.ask("Masukkan ID riwayat (contoh: SIM-0001): ")
        record = self._history_service.get_record(raw_id)
        self._view.render_simulation(
            record.result,
            "DETAIL RIWAYAT SIMULASI",
            self._build_detail_metadata(record),
        )

    # ------------------------------------------------------------ menu 4
    def _update_history_note(self) -> None:
        raw_id = self._view.ask("Masukkan ID riwayat yang akan diubah: ")
        record = self._history_service.get_record(raw_id)
        current_note = record.note if record.note else "-"
        self._view.show_info(f"Catatan saat ini untuk {record.id}: {current_note}")

        raw_note = self._view.ask("Catatan baru (kosongkan untuk menghapus catatan): ")
        updated = self._history_service.update_note(record.id, raw_note)
        new_note = updated.note if updated.note else "-"
        self._view.show_info(f"Catatan riwayat {updated.id} berhasil diperbarui menjadi: {new_note}")

    # ------------------------------------------------------------ menu 5
    def _delete_history(self) -> None:
        raw_id = self._view.ask("Masukkan ID riwayat yang akan dihapus: ")
        record = self._history_service.get_record(raw_id)
        self._view.show_info(
            f"Riwayat yang akan dihapus: {record.id} | "
            f"{record.created_at.strftime('%d-%m-%Y %H:%M:%S')} | "
            f"frame {record.frame_count} | hit {record.total_page_hits} | "
            f"fault {record.total_page_faults}"
        )

        if not self._view.ask_yes_no("Yakin ingin menghapus riwayat ini?"):
            self._view.show_info("Penghapusan dibatalkan.")
            return

        deleted = self._history_service.delete_record(record.id)
        self._view.show_info(f"Riwayat {deleted.id} berhasil dihapus.")

    # ------------------------------------------------------------ menu 6
    def _search_history(self) -> None:
        self._view.show_info(
            "Kosongkan kriteria yang tidak dipakai. Kriteria yang diisi digabung dengan AND."
        )
        raw_id = self._view.ask("Cari berdasarkan ID (kosongkan = lewati): ")
        raw_frames = self._view.ask("Filter jumlah frame (kosongkan = lewati): ")
        raw_faults = self._view.ask("Filter jumlah Page Fault (kosongkan = lewati): ")
        raw_date = self._view.ask("Filter tanggal DD-MM-YYYY (kosongkan = lewati): ")

        if not any((raw_id, raw_frames, raw_faults, raw_date)):
            self._view.show_info("Semua kriteria kosong; menampilkan seluruh riwayat.")

        records = self._history_service.filter_records(
            record_id=raw_id,
            frame_count=raw_frames,
            page_faults=raw_faults,
            date_text=raw_date,
        )
        self._view.show_history_list(
            records,
            title="HASIL PENCARIAN & FILTER",
            empty_message="Tidak ada riwayat yang cocok dengan kriteria.",
            summary_label="Jumlah ditemukan",
        )

    # ------------------------------------------------------------ menu 7
    def _show_statistics(self) -> None:
        statistics = self._statistics_service.calculate()
        self._view.show_statistics(statistics)

    # ------------------------------------------------------------ helper
    @staticmethod
    def _build_detail_metadata(record: HistoryRecord) -> list[tuple[str, str]]:
        return [
            ("ID Riwayat", record.id),
            ("Waktu", record.created_at.strftime("%d-%m-%Y %H:%M:%S")),
            ("Algoritma", record.algorithm_name),
            ("Catatan", record.note if record.note else "-"),
            ("Urutan halaman", ", ".join(str(page) for page in record.page_sequence)),
            ("Jumlah frame", str(record.frame_count)),
        ]
