"""Pengujian seluruh validator input."""

from __future__ import annotations

import unittest
from datetime import date

from exceptions import ValidationError
from validators.base_validator import BaseValidator
from validators.validators import (
    DateValidator,
    FrameCountValidator,
    NoteValidator,
    PageFaultCountValidator,
    PageSequenceValidator,
)


class TestPageSequenceValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = PageSequenceValidator()

    def test_accepts_comma_and_space_separators_and_zero(self) -> None:
        cases = {
            "1, 2, 3": (1, 2, 3),
            "1 2 3": (1, 2, 3),
            " 0, 5, 05, 2 ": (0, 5, 5, 2),
            "1 2,3\n4": (1, 2, 3, 4),
            "1, 1, 2": (1, 1, 2),
            "1, 2,": (1, 2),
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(self.validator.validate(raw), expected)

    def test_rejects_empty_non_numeric_and_negative_values(self) -> None:
        invalid_inputs = [
            "",
            "   ",
            ",,,",
            "1, a, 3",
            "1.5, 2",
            "-1, 2",
            "1;2",
            "1_0, 2",
            "1, 2, x",
            None,
            123,
        ]
        for raw in invalid_inputs:
            with self.subTest(raw=raw):
                with self.assertRaises(ValidationError):
                    self.validator.validate(raw)  # type: ignore[arg-type]

    def test_specific_messages(self) -> None:
        with self.assertRaisesRegex(ValidationError, "tidak boleh kosong"):
            self.validator.validate("   ")
        with self.assertRaisesRegex(ValidationError, "bukan bilangan bulat"):
            self.validator.validate("1, abc")
        with self.assertRaisesRegex(ValidationError, "tidak boleh negatif"):
            self.validator.validate("1, -2")


class TestFrameCountValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = FrameCountValidator()

    def test_accepts_positive_integers(self) -> None:
        self.assertEqual(self.validator.validate("1"), 1)
        self.assertEqual(self.validator.validate(" 3 "), 3)
        self.assertEqual(self.validator.validate("+2"), 2)

    def test_rejects_invalid_or_less_than_one(self) -> None:
        invalid_inputs = ["", "   ", "abc", "2.5", "0", "-1", "1_0", "²", None, 3]
        for raw in invalid_inputs:
            with self.subTest(raw=raw):
                with self.assertRaises(ValidationError):
                    self.validator.validate(raw)  # type: ignore[arg-type]

        with self.assertRaisesRegex(ValidationError, "minimal 1"):
            self.validator.validate("0")
        with self.assertRaisesRegex(ValidationError, "tidak boleh kosong"):
            self.validator.validate("")


class TestPageFaultCountValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = PageFaultCountValidator()

    def test_accepts_non_negative_integers(self) -> None:
        self.assertEqual(self.validator.validate("0"), 0)
        self.assertEqual(self.validator.validate("9"), 9)
        self.assertEqual(self.validator.validate(" 12 "), 12)

    def test_rejects_negative_and_non_integer(self) -> None:
        for raw in ("-1", "abc", "", "1.0", None, 3):
            with self.subTest(raw=raw):
                with self.assertRaises(ValidationError):
                    self.validator.validate(raw)  # type: ignore[arg-type]

        with self.assertRaisesRegex(ValidationError, "tidak boleh negatif"):
            self.validator.validate("-1")


class TestDateValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = DateValidator()

    def test_accepts_indonesian_and_iso_formats(self) -> None:
        self.assertEqual(self.validator.validate("01-01-2027"), date(2027, 1, 1))
        self.assertEqual(self.validator.validate("2027-01-01"), date(2027, 1, 1))
        self.assertEqual(self.validator.validate("29-02-2024"), date(2024, 2, 29))
        self.assertEqual(self.validator.validate(" 31-12-2026 "), date(2026, 12, 31))

    def test_rejects_invalid_dates_and_formats(self) -> None:
        for raw in (
            "29-02-2025",
            "31-04-2026",
            "2026-13-01",
            "abc",
            "",
            "   ",
            "01/01/2027",
            "2027-1-1",
            None,
            20270101,
        ):
            with self.subTest(raw=raw):
                with self.assertRaises(ValidationError):
                    self.validator.validate(raw)  # type: ignore[arg-type]


class TestNoteValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = NoteValidator()

    def test_normalizes_and_allows_empty_note(self) -> None:
        self.assertEqual(self.validator.validate("  simulasi   fifo  "), "simulasi fifo")
        self.assertEqual(self.validator.validate(""), "")
        self.assertEqual(self.validator.validate("   "), "")
        self.assertEqual(self.validator.validate(None), "")  # type: ignore[arg-type]

    def test_enforces_maximum_length(self) -> None:
        self.assertEqual(self.validator.validate("a" * 200), "a" * 200)
        with self.assertRaisesRegex(ValidationError, "maksimal 200"):
            self.validator.validate("a" * 201)

    def test_rejects_non_text_note(self) -> None:
        with self.assertRaises(ValidationError):
            self.validator.validate(123)  # type: ignore[arg-type]


class TestValidatorContract(unittest.TestCase):
    def test_all_validators_inherit_base_contract(self) -> None:
        validators = [
            PageSequenceValidator(),
            FrameCountValidator(),
            PageFaultCountValidator(),
            DateValidator(),
            NoteValidator(),
        ]
        for validator in validators:
            with self.subTest(validator=type(validator).__name__):
                self.assertIsInstance(validator, BaseValidator)

        with self.assertRaises(TypeError):
            BaseValidator()  # type: ignore[abstract]


if __name__ == "__main__":
    unittest.main()
