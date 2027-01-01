"""Tampilan terminal dan pembacaan input pengguna."""

from __future__ import annotations

from collections.abc import Sequence

from models.history_record import HistoryRecord
from models.simulation_result import SimulationResult
from models.statistics import SimulationStatistics


class ConsoleView:
    """Seluruh tampilan dan input terminal aplikasi.

    Kelas ini tidak mengandung logika bisnis. Ia hanya mencetak informasi,
    meminta input, dan memformat tabel agar rapi dan mudah dibaca.
    """

    SEPARATOR = "=" * 60

    # ------------------------------------------------------------------ menu
    def show_main_menu(self) -> None:
        print()
        print(self.SEPARATOR)
        print("SIMULASI PAGE REPLACEMENT FIFO".center(len(self.SEPARATOR)).rstrip())
        print("First In First Out (FIFO) - Final Project PBO".center(len(self.SEPARATOR)).rstrip())
        print(self.SEPARATOR)
        print("1. Jalankan Simulasi FIFO")
        print("2. Lihat Riwayat Simulasi")
        print("3. Detail Riwayat")
        print("4. Ubah Catatan Riwayat")
        print("5. Hapus Riwayat")
        print("6. Cari & Filter Riwayat")
        print("7. Statistik Simulasi")
        print("0. Keluar")
        print("-" * len(self.SEPARATOR))

    def ask_menu_choice(self) -> str:
        return input("Pilih menu [0-7]: ").strip()

    def ask(self, prompt: str) -> str:
        return input(prompt).strip()

    def ask_yes_no(self, prompt: str) -> bool:
        """Membaca jawaban ya/tidak; mengulang jika jawaban tidak dikenali."""
        while True:
            answer = input(f"{prompt} (y/n): ").strip().lower()
            if answer in ("y", "ya"):
                return True
            if answer in ("n", "tidak"):
                return False
            self.show_error("Jawaban tidak dikenali. Gunakan 'y' untuk ya atau 'n' untuk tidak.")

    # --------------------------------------------------------------- pesan
    def show_info(self, message: str) -> None:
        print(f"[INFO] {message}")

    def show_error(self, message: str) -> None:
        print(f"[ERROR] {message}")

    # --------------------------------------------------------------- helper
    def _print_title(self, title: str) -> None:
        print()
        print(self.SEPARATOR)
        print(title.center(len(self.SEPARATOR)).rstrip())
        print(self.SEPARATOR)

    @staticmethod
    def _format_table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
        """Membentuk tabel teks dengan lebar kolom menyesuaikan isi."""
        header_cells = [str(header) for header in headers]
        body_cells = [[str(cell) for cell in row] for row in rows]

        widths = [len(header) for header in header_cells]
        for row in body_cells:
            if len(row) != len(header_cells):
                raise ValueError("Jumlah kolom pada baris tabel tidak sesuai dengan header.")
            for index, cell in enumerate(row):
                widths[index] = max(widths[index], len(cell))

        lines: list[str] = []
        header_line = "| " + " | ".join(
            header.ljust(widths[index]) for index, header in enumerate(header_cells)
        ) + " |"
        separator_line = "|" + "|".join("-" * (width + 2) for width in widths) + "|"
        lines.append(header_line)
        lines.append(separator_line)

        for row in body_cells:
            lines.append(
                "| " + " | ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)) + " |"
            )
        return "\n".join(lines)

    @staticmethod
    def _shorten(text: str, max_length: int = 30) -> str:
        if len(text) <= max_length:
            return text
        return text[: max_length - 3].rstrip() + "..."

    # ---------------------------------------------------------- simulasi
    def render_simulation(
        self,
        result: SimulationResult,
        title: str = "SIMULASI PAGE REPLACEMENT FIFO",
        metadata: Sequence[tuple[str, str]] | None = None,
    ) -> None:
        """Menampilkan tabel proses, ringkasan, dan informasi tambahan."""
        self._print_title(title)

        if metadata:
            for label, value in metadata:
                print(f"{label:<16}: {value}")
            print()

        headers = ["Page"] + [f"Frame {index}" for index in range(1, result.frame_count + 1)]
        headers += ["Status", "Digantikan"]

        rows: list[list[object]] = []
        for step in result.steps:
            frame_cells = ["-" if page is None else str(page) for page in step.frames]
            evicted_cell = "-" if step.evicted_page is None else str(step.evicted_page)
            rows.append([step.page, *frame_cells, step.status, evicted_cell])

        print(self._format_table(headers, rows))
        print()
        print(self.SEPARATOR)
        print(f"{'TOTAL PAGE HIT':<17}: {result.total_page_hits}")
        print(f"{'TOTAL PAGE FAULT':<17}: {result.total_page_faults}")
        print(f"{'HIT RATIO':<17}: {result.hit_ratio:.2f}%")
        print(f"{'FAULT RATIO':<17}: {result.fault_ratio:.2f}%")
        print(self.SEPARATOR)

    # ------------------------------------------------------------ riwayat
    def show_history_list(
        self,
        records: Sequence[HistoryRecord],
        *,
        title: str = "RIWAYAT SIMULASI",
        empty_message: str = "Belum ada riwayat simulasi.",
        summary_label: str = "Total riwayat",
    ) -> None:
        """Menampilkan daftar riwayat dalam bentuk tabel ringkas."""
        self._print_title(title)

        if not records:
            print(empty_message)
            print(self.SEPARATOR)
            return

        headers = ["ID", "Waktu", "Frame", "Halaman", "Hit", "Fault", "Hit %", "Fault %", "Catatan"]
        rows: list[list[object]] = []
        for record in records:
            note = record.note if record.note else "-"
            rows.append(
                [
                    record.id,
                    record.created_at.strftime("%d-%m-%Y %H:%M:%S"),
                    record.frame_count,
                    record.total_requests,
                    record.total_page_hits,
                    record.total_page_faults,
                    f"{record.hit_ratio:.2f}%",
                    f"{record.fault_ratio:.2f}%",
                    self._shorten(note, 30),
                ]
            )

        print(self._format_table(headers, rows))
        print(self.SEPARATOR)
        print(f"{summary_label:<22}: {len(records)}")

    # ---------------------------------------------------------- statistik
    def show_statistics(self, statistics: SimulationStatistics) -> None:
        """Menampilkan ringkasan statistik seluruh riwayat."""
        self._print_title("STATISTIK SIMULASI")

        def describe(record: HistoryRecord | None) -> str:
            if record is None:
                return "-"
            return f"{record.id} ({record.total_page_faults} fault)"

        label_width = 34
        print(f"{'Total simulasi':<{label_width}}: {statistics.total_simulations}")
        print(f"{'Rata-rata Page Hit':<{label_width}}: {statistics.average_page_hits:.2f}")
        print(f"{'Rata-rata Page Fault':<{label_width}}: {statistics.average_page_faults:.2f}")
        print(
            f"{'Page Fault paling sedikit':<{label_width}}: "
            f"{describe(statistics.least_fault_record)}"
        )
        print(
            f"{'Page Fault paling banyak':<{label_width}}: "
            f"{describe(statistics.most_fault_record)}"
        )
        print(
            f"{'Persentase keberhasilan Page Hit':<{label_width}}: "
            f"{statistics.hit_success_percentage:.2f}%"
        )
        print(self.SEPARATOR)
        if statistics.total_simulations == 0:
            print("Belum ada riwayat simulasi untuk dihitung.")
