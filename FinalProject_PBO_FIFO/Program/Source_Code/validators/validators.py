"""Kumpulan validator konkret untuk input aplikasi."""

from __future__ import annotations

import re
from datetime import date, datetime

from exceptions import ValidationError
from models.history_record import MAX_NOTE_LENGTH
from validators.base_validator import BaseValidator

_INTEGER_PATTERN = re.compile(r"^[+-]?[0-9]+$")
_ISO_DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
_SEQUENCE_SEPARATOR_PATTERN = re.compile(r"[,\s]+")


def _parse_integer(raw_value: object, label: str) -> int:
    """Mengubah teks menjadi int dengan aturan ketat.

    Pola eksplisit dipakai agar nilai seperti ``1_0`` atau ``²`` tidak
    diterima oleh int() Python, dan agar pesan kesalahan konsisten.
    """
    if not isinstance(raw_value, str):
        raise ValidationError(f"{label} harus berupa teks input.")
    text = raw_value.strip()
    if not text:
        raise ValidationError(f"{label} tidak boleh kosong.")
    if not _INTEGER_PATTERN.fullmatch(text):
        raise ValidationError(f"{label} harus berupa bilangan bulat yang valid.")
    return int(text)


class PageSequenceValidator(BaseValidator):
    """Memvalidasi urutan halaman CPU yang dipisahkan koma dan/atau spasi."""

    def validate(self, raw_value: str) -> tuple[int, ...]:
        if not isinstance(raw_value, str):
            raise ValidationError("Urutan halaman harus berupa teks input.")

        text = raw_value.strip()
        if not text:
            raise ValidationError("Urutan halaman tidak boleh kosong.")

        tokens = [token for token in _SEQUENCE_SEPARATOR_PATTERN.split(text) if token]
        if not tokens:
            raise ValidationError("Urutan halaman tidak boleh kosong.")

        pages: list[int] = []
        for token in tokens:
            if not _INTEGER_PATTERN.fullmatch(token):
                raise ValidationError(
                    f"Halaman '{token}' bukan bilangan bulat yang valid. "
                    "Gunakan bilangan bulat minimal 0, dipisahkan koma atau spasi."
                )
            page = int(token)
            if page < 0:
                raise ValidationError(f"Nomor halaman tidak boleh negatif: {page}.")
            pages.append(page)
        return tuple(pages)


class FrameCountValidator(BaseValidator):
    """Memvalidasi jumlah frame RAM: bilangan bulat minimal 1."""

    def validate(self, raw_value: str) -> int:
        value = _parse_integer(raw_value, "Jumlah frame RAM")
        if value < 1:
            raise ValidationError("Jumlah frame RAM minimal 1.")
        return value


class PageFaultCountValidator(BaseValidator):
    """Memvalidasi jumlah Page Fault untuk kriteria filter: bilangan bulat >= 0."""

    def validate(self, raw_value: str) -> int:
        value = _parse_integer(raw_value, "Jumlah Page Fault")
        if value < 0:
            raise ValidationError("Jumlah Page Fault tidak boleh negatif.")
        return value


class DateValidator(BaseValidator):
    """Memvalidasi tanggal dengan format utama DD-MM-YYYY atau ISO YYYY-MM-DD."""

    def validate(self, raw_value: str) -> date:
        if not isinstance(raw_value, str):
            raise ValidationError("Tanggal harus berupa teks input.")

        text = raw_value.strip()
        if not text:
            raise ValidationError("Tanggal tidak boleh kosong.")

        date_format = "%Y-%m-%d" if _ISO_DATE_PATTERN.fullmatch(text) else "%d-%m-%Y"
        try:
            return datetime.strptime(text, date_format).date()
        except ValueError as exc:
            raise ValidationError(
                "Tanggal tidak valid. Gunakan format DD-MM-YYYY (contoh: 01-01-2027) "
                "atau YYYY-MM-DD."
            ) from exc


class NoteValidator(BaseValidator):
    """Merapikan catatan opsional dan membatasi panjangnya."""

    def validate(self, raw_value: str) -> str:
        if raw_value is None:
            return ""
        if not isinstance(raw_value, str):
            raise ValidationError("Catatan harus berupa teks.")
        normalized = " ".join(raw_value.split())
        if len(normalized) > MAX_NOTE_LENGTH:
            raise ValidationError(f"Catatan maksimal {MAX_NOTE_LENGTH} karakter.")
        return normalized
