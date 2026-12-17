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

    # ------------------------------------------------------------------
    # Satıra Git — FR-11 sınır değerleri
    # ------------------------------------------------------------------
    def test_validate_line_number_empty_text(self) -> None:
        self.assertEqual(text_ops.validate_line_number("", 1), 1)
        for bad in (0, 2, -1):
            with self.subTest(line=bad):
                with self.assertRaises(InvalidLineNumberError):
                    text_ops.validate_line_number("", bad)

    def test_validate_line_number_trailing_newline_adds_line(self) -> None:
        self.assertEqual(text_ops.validate_line_number("a\n", 2), 2)
        with self.assertRaises(InvalidLineNumberError):
            text_ops.validate_line_number("a\n", 3)

    # ------------------------------------------------------------------
    # Satır sonu boşlukları — FR-15
    # ------------------------------------------------------------------
    def test_trim_trailing_whitespace_single_line(self) -> None:
        self.assertEqual(text_ops.trim_trailing_whitespace("abc  \t"), "abc")
        self.assertEqual(text_ops.trim_trailing_whitespace("  abc"), "  abc")
        self.assertEqual(text_ops.trim_trailing_whitespace(""), "")
        self.assertEqual(text_ops.trim_trailing_whitespace("   "), "")

    def test_trim_trailing_whitespace_keeps_final_newline(self) -> None:
        self.assertEqual(text_ops.trim_trailing_whitespace("a \nb\t\n"), "a\nb\n")

    # ------------------------------------------------------------------
    # İstatistikler — FR-16 (okuma süresi: dakikada 200 kelime, yukarı yuvarlanır)
    # ------------------------------------------------------------------
    def test_reading_time_boundaries(self) -> None:
        cases = {1: 1, 199: 60, 200: 60, 201: 61, 400: 120}
        for words, seconds in cases.items():
            with self.subTest(words=words):
                stats = text_ops.compute_stats(" ".join(["kelime"] * words))
                self.assertEqual(stats.word_count, words)
                self.assertEqual(stats.reading_time_seconds, seconds)

    def test_compute_stats_whitespace_and_newlines(self) -> None:
        stats = text_ops.compute_stats("  \t ")
        self.assertEqual((stats.char_count, stats.word_count, stats.line_count), (4, 0, 1))
        self.assertEqual(stats.reading_time_seconds, 0)

        stats = text_ops.compute_stats("a\n")
        self.assertEqual(stats.line_count, 2)
        self.assertEqual(stats.char_count_no_spaces, 1)

    # ------------------------------------------------------------------
    # Türkçe harf dönüşümleri — FR-12 / NFR-03
    # ------------------------------------------------------------------
    def test_turkish_uppercase(self) -> None:
        self.assertEqual(text_ops.to_uppercase("istanbul ılık çağrı"), "İSTANBUL ILIK ÇAĞRI")

    def test_turkish_lowercase(self) -> None:
        self.assertEqual(text_ops.to_lowercase("İZMİR IĞDIR ÖZGÜŞ"), "izmir ığdır özgüş")

    def test_turkish_titlecase(self) -> None:
        cases = {
            "istanbul ılık": "İstanbul Ilık",
            "İZMİR'İN 3ÜNCÜ ŞEHRİ": "İzmir'in 3üncü Şehri",
            "çok güzel bir gün": "Çok Güzel Bir Gün",
        }
        for source, expected in cases.items():
            with self.subTest(text=source):
                self.assertEqual(text_ops.to_titlecase(source), expected)

    def test_case_transformations_on_empty_text(self) -> None:
        for transform in (text_ops.to_uppercase, text_ops.to_lowercase, text_ops.to_titlecase):
            self.assertEqual(transform(""), "")

    def test_upper_lower_roundtrip(self) -> None:
        text = "ışık İğne çiğdem ÖĞÜŞ"
        self.assertEqual(
            text_ops.to_lowercase(text_ops.to_uppercase(text)), text_ops.to_lowercase(text)
        )

    # ------------------------------------------------------------------
    # Satır sıralama — FR-13 (Türk alfabesi)
    # ------------------------------------------------------------------
    def test_sort_lines_turkish_alphabet(self) -> None:
        text = "zeytin\nçilek\ncam\nişte\nIşık\nÖrdek\nodun\nşeker\nsu\nüzüm\nuzun\ngül\nğ"
        expected = "cam\nçilek\ngül\nğ\nIşık\nişte\nodun\nÖrdek\nsu\nşeker\nuzun\nüzüm\nzeytin"
        self.assertEqual(text_ops.sort_lines(text), expected)

    def test_sort_lines_reverse_and_trailing_newline(self) -> None:
        self.assertEqual(text_ops.sort_lines("b\na\nc\n", reverse=True), "c\nb\na\n")
        self.assertEqual(text_ops.sort_lines(""), "")
        self.assertEqual(text_ops.sort_lines("tek"), "tek")

    # ------------------------------------------------------------------
    # Tekrar eden satırları temizleme
    # ------------------------------------------------------------------
    def test_remove_duplicate_lines_keeps_first_order(self) -> None:
        self.assertEqual(text_ops.remove_duplicate_lines("b\na\nb\nc\na"), "b\na\nc")

    def test_remove_duplicate_lines_keeps_blank_lines_and_newline(self) -> None:
        self.assertEqual(text_ops.remove_duplicate_lines("a\n\na\n\nb\n"), "a\n\n\nb\n")

    def test_remove_duplicate_lines_is_exact_match(self) -> None:
        self.assertEqual(text_ops.remove_duplicate_lines("a\na \nA"), "a\na \nA")
        self.assertEqual(text_ops.remove_duplicate_lines(""), "")

    def test_remove_empty_lines_edge_cases(self) -> None:
        self.assertEqual(text_ops.remove_empty_lines(""), "")
        self.assertEqual(text_ops.remove_empty_lines("\n\n  \n"), "")
        self.assertEqual(text_ops.remove_empty_lines("a\n\n"), "a\n")

    # ------------------------------------------------------------------
    # Şüpheli karakter bulma
    # ------------------------------------------------------------------
    def test_find_suspicious_chars_clean_turkish_text(self) -> None:
        self.assertEqual(text_ops.find_suspicious_chars("Çağrı ılık şiir\tÖĞÜ\n"), [])

    def test_find_suspicious_chars_detects_each_kind(self) -> None:
        text = "a​b\nc‮d pаypal x y \x1b"
        found = {(f.code, f.line, f.column, f.kind) for f in text_ops.find_suspicious_chars(text)}
        self.assertEqual(
            found,
            {
                ("U+200B", 1, 2, text_ops.KIND_INVISIBLE),
                ("U+202E", 2, 2, text_ops.KIND_BIDI),
                ("U+0430", 2, 6, text_ops.KIND_HOMOGLYPH),
                ("U+00A0", 2, 13, text_ops.KIND_SPACE),
                ("U+001B", 2, 16, text_ops.KIND_CONTROL),
            },
        )

    def test_emoji_joiner_is_not_suspicious(self) -> None:
        self.assertEqual(text_ops.find_suspicious_chars("\U0001F468‍\U0001F469"), [])

    def test_pure_cyrillic_word_is_not_homoglyph(self) -> None:
        self.assertEqual(text_ops.find_suspicious_chars("привет dünya"), [])

    # ------------------------------------------------------------------
    # Arayüz indeks dönüşümü (emoji, Tk'da 2 birim sayılabilir)
    # ------------------------------------------------------------------
    def test_tk_column_to_python_with_emoji(self) -> None:
        line = "a\U0001F600b"
        self.assertEqual(text_ops.tk_column_to_python(line, 3, astral_width=2), 2)
        self.assertEqual(text_ops.tk_column_to_python(line, 2, astral_width=1), 2)
        self.assertEqual(text_ops.tk_column_to_python(line, 99, astral_width=1), 3)

    def test_tk_index_mapper_roundtrip(self) -> None:
        text = "x\n\U0001F600ab\nson"
        mapper = text_ops.TkIndexMapper(text, astral_width=2)
        start, end = mapper.span_to_tk(3, 5, 2, 2)
        self.assertEqual((start, end), ("2.2", "2.4"))
        self.assertEqual(mapper.from_tk(start), 3)
        self.assertEqual(mapper.from_tk("3.0"), 6)


if __name__ == "__main__":
    unittest.main()
