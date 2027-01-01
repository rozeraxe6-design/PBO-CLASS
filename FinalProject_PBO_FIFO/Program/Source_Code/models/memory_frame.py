"""Model satu frame (slot) memori RAM."""

from __future__ import annotations


def _validate_page_number(page_number: int) -> None:
    """Memastikan nomor halaman adalah bilangan bulat >= 0."""
    if isinstance(page_number, bool) or not isinstance(page_number, int) or page_number < 0:
        raise ValueError("Nomor halaman harus bilangan bulat minimal 0.")


class MemoryFrame:
    """Merepresentasikan satu slot frame pada RAM.

    Atribut ``loaded_at_step`` mencatat langkah saat halaman yang sekarang
    berada di frame ini dimuat. Algoritma FIFO memakai nilai tersebut untuk
    menentukan halaman mana yang paling lama berada di memori. Page hit
    sengaja tidak mengubah ``loaded_at_step``.
    """

    def __init__(self, slot_number: int) -> None:
        if isinstance(slot_number, bool) or not isinstance(slot_number, int) or slot_number < 1:
            raise ValueError("Nomor slot frame harus bilangan bulat minimal 1.")
        self._slot_number: int = slot_number
        self._page_number: int | None = None
        self._loaded_at_step: int | None = None

    @property
    def slot_number(self) -> int:
        """Nomor urut frame (mulai dari 1)."""
        return self._slot_number

    @property
    def page_number(self) -> int | None:
        """Nomor halaman yang sedang menempati frame, atau None jika kosong."""
        return self._page_number

    @property
    def loaded_at_step(self) -> int | None:
        """Langkah saat halaman saat ini dimuat ke frame."""
        return self._loaded_at_step

    @property
    def is_empty(self) -> bool:
        """True jika frame belum berisi halaman."""
        return self._page_number is None

    def load(self, page_number: int, step_number: int) -> None:
        """Memuat halaman ke frame ini pada langkah tertentu."""
        _validate_page_number(page_number)
        if isinstance(step_number, bool) or not isinstance(step_number, int) or step_number < 1:
            raise ValueError("Nomor langkah harus bilangan bulat minimal 1.")
        self._page_number = page_number
        self._loaded_at_step = step_number

    def clear(self) -> None:
        """Mengosongkan frame."""
        self._page_number = None
        self._loaded_at_step = None

    def snapshot(self) -> int | None:
        """Mengembalikan nomor halaman di frame untuk keperluan pencatatan."""
        return self._page_number
