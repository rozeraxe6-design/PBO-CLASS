"""Model hasil satu langkah permintaan halaman."""

from __future__ import annotations

from typing import Any, Iterable


def _validate_page_value(value: Any, label: str, *, allow_none: bool = False) -> int | None:
    """Validasi nilai halaman pada snapshot frame."""
    if value is None:
        if allow_none:
            return None
        raise ValueError(f"{label} tidak boleh kosong.")
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} harus bilangan bulat minimal 0.")
    return value


class SimulationStep:
    """Data yang tidak berubah untuk satu langkah simulasi.

    Menyimpan halaman yang diminta, potret seluruh frame setelah langkah
    tersebut diproses, status hit/fault, dan halaman yang digantikan (jika ada).
    """

    PAGE_HIT = "PAGE HIT"
    PAGE_FAULT = "PAGE FAULT"

    def __init__(
        self,
        step_number: int,
        page: int,
        frames: Iterable[int | None],
        is_hit: bool,
        evicted_page: int | None = None,
    ) -> None:
        if isinstance(step_number, bool) or not isinstance(step_number, int) or step_number < 1:
            raise ValueError("Nomor langkah harus bilangan bulat minimal 1.")
        _validate_page_value(page, "Nomor halaman")
        if not isinstance(is_hit, bool):
            raise ValueError("Status hit harus bernilai boolean.")

        frames_tuple = tuple(frames)
        if not frames_tuple:
            raise ValueError("Snapshot frame tidak boleh kosong.")
        validated_frames = tuple(
            _validate_page_value(value, "Isi frame", allow_none=True) for value in frames_tuple
        )
        if page not in validated_frames:
            raise ValueError(f"Halaman {page} harus tampak pada snapshot frame langkah {step_number}.")

        if evicted_page is not None:
            _validate_page_value(evicted_page, "Halaman yang digantikan")
            if is_hit:
                raise ValueError("Page hit tidak boleh memiliki halaman yang digantikan.")
            if evicted_page in validated_frames:
                raise ValueError("Halaman yang digantikan tidak boleh masih berada di frame.")

        self._step_number: int = step_number
        self._page: int = page
        self._frames: tuple[int | None, ...] = validated_frames
        self._is_hit: bool = is_hit
        self._evicted_page: int | None = evicted_page

    @property
    def step_number(self) -> int:
        return self._step_number

    @property
    def page(self) -> int:
        return self._page

    @property
    def frames(self) -> tuple[int | None, ...]:
        return self._frames

    @property
    def is_hit(self) -> bool:
        return self._is_hit

    @property
    def evicted_page(self) -> int | None:
        return self._evicted_page

    @property
    def status(self) -> str:
        return self.PAGE_HIT if self._is_hit else self.PAGE_FAULT

    def to_dict(self) -> dict[str, Any]:
        """Representasi JSON untuk satu langkah."""
        return {
            "step": self._step_number,
            "page": self._page,
            "frames": list(self._frames),
            "status": self.status,
            "evicted_page": self._evicted_page,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SimulationStep":
        """Membangun SimulationStep dari data JSON dengan validasi ketat."""
        if not isinstance(data, dict):
            raise ValueError("Data langkah harus berupa objek JSON.")

        required_fields = ("step", "page", "frames", "status")
        missing = [field for field in required_fields if field not in data]
        if missing:
            raise ValueError(f"Field langkah tidak lengkap: {', '.join(missing)}.")

        frames = data["frames"]
        if not isinstance(frames, list):
            raise ValueError("Field 'frames' pada langkah harus berupa daftar.")

        status = data["status"]
        if status not in (cls.PAGE_HIT, cls.PAGE_FAULT):
            raise ValueError(f"Status langkah tidak dikenal: {status!r}.")

        return cls(
            step_number=data["step"],
            page=data["page"],
            frames=frames,
            is_hit=status == cls.PAGE_HIT,
            evicted_page=data.get("evicted_page"),
        )
