"""Kontrak abstrak untuk seluruh validator input."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseValidator(ABC):
    """Kontrak validasi dan parsing nilai mentah dari pengguna.

    Setiap subclass memiliki method :meth:`validate` dengan nama yang sama
    tetapi aturan dan tipe hasil yang berbeda. Service dan pengujian dapat
    memperlakukan semua validator melalui kontrak ini (polimorfisme).
    """

    @abstractmethod
    def validate(self, raw_value: str) -> Any:
        """Memvalidasi ``raw_value`` dan mengembalikan nilai yang sudah bersih.

        Harus melempar :class:`exceptions.ValidationError` jika input tidak sah.
        """
        raise NotImplementedError
