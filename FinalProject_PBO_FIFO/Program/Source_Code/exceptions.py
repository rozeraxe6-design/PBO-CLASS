"""Pengecualian (exception) khusus aplikasi.

Semua error yang memang diperkirakan terjadi karena input pengguna atau
kondisi penyimpanan diturunkan dari AppError. Dengan demikian lapisan CLI
dapat menampilkan pesan yang ramah tanpa menghentikan program.
"""

from __future__ import annotations


class AppError(Exception):
    """Induk seluruh error aplikasi yang dapat ditampilkan ke pengguna."""


class ValidationError(AppError):
    """Input atau data tidak memenuhi aturan validasi."""


class StorageError(AppError):
    """File riwayat tidak dapat dibaca, ditulis, atau isinya rusak."""


class RecordNotFoundError(AppError):
    """Riwayat dengan ID tertentu tidak ditemukan."""


class SimulationError(AppError):
    """Simulasi tidak dapat dijalankan karena keadaan internal tidak valid."""
