"""Model satu riwayat simulasi yang disimpan secara permanen."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from models.simulation_result import SimulationResult
from models.simulation_step import SimulationStep

MAX_NOTE_LENGTH = 200


class HistoryRecord:
    """Riwayat simulasi: hasil simulasi beserta identitas dan catatan.

    ID, waktu pembuatan, dan hasil simulasi bersifat tetap. Satu-satunya
    informasi yang dapat diubah adalah catatan, dan perubahan itu dilakukan
    dengan membuat objek riwayat baru melalui :meth:`with_note`.
    """

    def __init__(
        self,
        record_id: str,
        created_at: datetime,
        result: SimulationResult,
        note: str = "",
    ) -> None:
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError("ID riwayat tidak boleh kosong.")
        if not isinstance(created_at, datetime):
            raise ValueError("Waktu pembuatan riwayat harus berupa datetime.")
        if not isinstance(result, SimulationResult):
            raise ValueError("Hasil simulasi riwayat tidak valid.")
        if not isinstance(note, str):
            raise ValueError("Catatan riwayat harus berupa teks.")
        if len(note) > MAX_NOTE_LENGTH:
            raise ValueError(f"Catatan riwayat maksimal {MAX_NOTE_LENGTH} karakter.")

        self._record_id: str = record_id.strip()
        self._created_at: datetime = created_at
        self._result: SimulationResult = result
        self._note: str = note

    @property
    def id(self) -> str:
        return self._record_id

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def simulation_date(self) -> date:
        """Tanggal lokal saat riwayat dibuat (dipakai untuk filter tanggal)."""
        return self._created_at.date()

    @property
    def result(self) -> SimulationResult:
        return self._result

    @property
    def note(self) -> str:
        return self._note

    @property
    def algorithm_name(self) -> str:
        return self._result.algorithm_name

    @property
    def frame_count(self) -> int:
        return self._result.frame_count

    @property
    def page_sequence(self) -> tuple[int, ...]:
        return self._result.page_sequence

    @property
    def steps(self) -> tuple[SimulationStep, ...]:
        return self._result.steps

    @property
    def total_requests(self) -> int:
        return self._result.total_requests

    @property
    def total_page_hits(self) -> int:
        return self._result.total_page_hits

    @property
    def total_page_faults(self) -> int:
        return self._result.total_page_faults

    @property
    def hit_ratio(self) -> float:
        return self._result.hit_ratio

    @property
    def fault_ratio(self) -> float:
        return self._result.fault_ratio

    def with_note(self, note: str) -> "HistoryRecord":
        """Mengembalikan salinan riwayat dengan catatan baru."""
        return HistoryRecord(
            record_id=self._record_id,
            created_at=self._created_at,
            result=self._result,
            note=note,
        )

    def to_dict(self) -> dict[str, Any]:
        """Representasi JSON lengkap untuk disimpan ke file riwayat."""
        return {
            "id": self._record_id,
            "created_at": self._created_at.isoformat(timespec="seconds"),
            "note": self._note,
            "algorithm": self._result.algorithm_name,
            "frame_count": self._result.frame_count,
            "page_sequence": list(self._result.page_sequence),
            "steps": [step.to_dict() for step in self._result.steps],
            "total_page_hits": self._result.total_page_hits,
            "total_page_faults": self._result.total_page_faults,
            "hit_ratio": round(self._result.hit_ratio, 2),
            "fault_ratio": round(self._result.fault_ratio, 2),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HistoryRecord":
        """Membangun riwayat dari JSON dan memeriksa konsistensi datanya."""
        if not isinstance(data, dict):
            raise ValueError("Data riwayat harus berupa objek JSON.")

        required_fields = (
            "id",
            "created_at",
            "algorithm",
            "frame_count",
            "page_sequence",
            "steps",
            "total_page_hits",
            "total_page_faults",
        )
        missing = [field for field in required_fields if field not in data]
        if missing:
            raise ValueError(f"Field wajib riwayat tidak ditemukan: {', '.join(missing)}.")

        record_id = data["id"]
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError("ID riwayat tidak valid.")

        created_text = data["created_at"]
        if not isinstance(created_text, str):
            raise ValueError("Waktu pembuatan riwayat harus berupa teks ISO 8601.")
        try:
            created_at = datetime.fromisoformat(created_text)
        except ValueError as exc:
            raise ValueError("Format waktu pembuatan riwayat tidak valid.") from exc

        algorithm = data["algorithm"]
        if not isinstance(algorithm, str) or not algorithm.strip():
            raise ValueError("Nama algoritma pada riwayat tidak valid.")

        frame_count = data["frame_count"]
        if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 1:
            raise ValueError("Jumlah frame pada riwayat harus bilangan bulat minimal 1.")

        raw_sequence = data["page_sequence"]
        if not isinstance(raw_sequence, list):
            raise ValueError("Urutan halaman pada riwayat harus berupa daftar.")
        for page in raw_sequence:
            if isinstance(page, bool) or not isinstance(page, int) or page < 0:
                raise ValueError("Urutan halaman pada riwayat berisi nilai yang tidak valid.")

        raw_steps = data["steps"]
        if not isinstance(raw_steps, list):
            raise ValueError("Langkah simulasi pada riwayat harus berupa daftar.")

        try:
            steps = tuple(SimulationStep.from_dict(item) for item in raw_steps)
            result = SimulationResult(
                algorithm_name=algorithm,
                frame_count=frame_count,
                page_sequence=raw_sequence,
                steps=steps,
            )
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Hasil simulasi pada riwayat tidak konsisten: {exc}") from exc

        stored_hits = data["total_page_hits"]
        stored_faults = data["total_page_faults"]
        if isinstance(stored_hits, bool) or not isinstance(stored_hits, int) or stored_hits < 0:
            raise ValueError("Total Page Hit pada riwayat tidak valid.")
        if isinstance(stored_faults, bool) or not isinstance(stored_faults, int) or stored_faults < 0:
            raise ValueError("Total Page Fault pada riwayat tidak valid.")
        if stored_hits != result.total_page_hits or stored_faults != result.total_page_faults:
            raise ValueError(
                "Total Page Hit/Fault tidak konsisten dengan langkah simulasi "
                f"(tersimpan {stored_hits}/{stored_faults}, "
                f"seharusnya {result.total_page_hits}/{result.total_page_faults})."
            )

        note = data.get("note", "")
        if not isinstance(note, str):
            raise ValueError("Catatan riwayat harus berupa teks.")

        return cls(record_id=record_id, created_at=created_at, result=result, note=note)
