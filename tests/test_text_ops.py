"""Metin işlemleri ve istatistik birim testleri (Modül 4)."""

import unittest

from src.core import text_ops
from src.core.models import InvalidLineNumberError


class TestTextOps(unittest.TestCase):
    def test_compute_stats_empty_text(self) -> None:
        stats = text_ops.compute_stats("")
        self.assertEqual(stats.char_count, 0)
        self.assertEqual(stats.char_count_no_spaces, 0)
        self.assertEqual(stats.word_count, 0)
        self.assertEqual(stats.line_count, 0)
        self.assertEqual(stats.reading_time_seconds, 0)

    def test_compute_stats_multiline_turkish(self) -> None:
        text = "Merhaba dünya\nİkinci satır burada"
        stats = text_ops.compute_stats(text)
        self.assertEqual(stats.word_count, 5)
        self.assertEqual(stats.line_count, 2)
        self.assertEqual(stats.char_count, len(text))
        self.assertGreater(stats.reading_time_seconds, 0)

    def test_case_transformations(self) -> None:
        self.assertEqual(text_ops.to_uppercase("merhaba"), "MERHABA")
        self.assertEqual(text_ops.to_lowercase("MERHABA"), "merhaba")
        self.assertEqual(text_ops.to_titlecase("merhaba dünya"), "Merhaba Dünya")

    def test_sort_and_cleanup_lines(self) -> None:
        self.assertEqual(text_ops.sort_lines("armut\nelma\nbadem"), "armut\nbadem\nelma")
        self.assertEqual(text_ops.remove_empty_lines("a\n   \nb\n\nc"), "a\nb\nc")
        self.assertEqual(text_ops.trim_trailing_whitespace("abc   \ndef\t "), "abc\ndef")

    def test_validate_line_number_bva(self) -> None:
        text = "satir 1\nsatir 2\nsatir 3"
        self.assertEqual(text_ops.validate_line_number(text, 1), 1)
        self.assertEqual(text_ops.validate_line_number(text, 3), 3)

        with self.assertRaises(InvalidLineNumberError):
            text_ops.validate_line_number(text, 0)
        with self.assertRaises(InvalidLineNumberError):
            text_ops.validate_line_number(text, 4)

    # TODO (Modül 4): Boş metinde validate_line_number(1) ve (2), tek satırlık metinde satır sonu temizliği testleri ekle.


if __name__ == "__main__":
    unittest.main()
