"""Bul ve Değiştir birim testleri (Modül 4)."""

import unittest

from src.core import search_replace
from src.core.models import SearchMatch


class TestSearchReplace(unittest.TestCase):
    def test_find_all_empty_query(self) -> None:
        self.assertEqual(search_replace.find_all("Merhaba dünya", ""), [])

    def test_find_all_case_sensitivity_and_positions(self) -> None:
        text = "Elma armut\nelma ELMA"
        insensitive = search_replace.find_all(text, "elma", case_sensitive=False)
        self.assertEqual(len(insensitive), 3)
        self.assertEqual((insensitive[0].line, insensitive[0].column), (1, 1))
        self.assertEqual((insensitive[1].line, insensitive[1].column), (2, 1))

        sensitive = search_replace.find_all(text, "elma", case_sensitive=True)
        self.assertEqual(len(sensitive), 1)
        self.assertEqual((sensitive[0].line, sensitive[0].column), (2, 1))

    def test_find_all_whole_word(self) -> None:
        text = "kod kodlama kodlar kod"
        matches = search_replace.find_all(text, "kod", whole_word=True)
        self.assertEqual(len(matches), 2)

    def test_find_next_and_previous_wrap(self) -> None:
        text = "bir iki bir"
        first = search_replace.find_next(text, "bir", start_index=0)
        self.assertIsNotNone(first)
        self.assertEqual(first.start, 0)

        wrapped = search_replace.find_next(text, "bir", start_index=10, wrap=True)
        self.assertIsNotNone(wrapped)
        self.assertEqual(wrapped.start, 0)

        prev_wrapped = search_replace.find_previous(text, "bir", start_index=0, wrap=True)
        self.assertIsNotNone(prev_wrapped)
        self.assertEqual(prev_wrapped.start, 8)

    def test_replace_one_and_replace_all(self) -> None:
        text = "test bir test iki"
        match = search_replace.find_next(text, "test", start_index=0)
        self.assertIsNotNone(match)
        replaced_one = search_replace.replace_one(text, match, "deneme")
        self.assertEqual(replaced_one, "deneme bir test iki")

        replaced_all, count = search_replace.replace_all(text, "test", "deneme")
        self.assertEqual(replaced_all, "deneme bir deneme iki")
        self.assertEqual(count, 2)

        unchanged, zero_count = search_replace.replace_all(text, "", "x")
        self.assertEqual(unchanged, text)
        self.assertEqual(zero_count, 0)

    # ------------------------------------------------------------------
    # Regex özel karakterleri düz metin olarak aranmalı — FR-08 / FR-10
    # ------------------------------------------------------------------
    def test_regex_special_characters_are_literal(self) -> None:
        text = "a+b aab [test] t (1) 1 a.b axb * \\d"
        cases = {"a+b": 1, "[test]": 1, "(1)": 1, "a.b": 1, "*": 1, "\\d": 1}
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(len(search_replace.find_all(text, query)), expected)

    def test_whole_word_with_punctuation_query(self) -> None:
        self.assertEqual(len(search_replace.find_all("x (1) y(1)", "(1)", whole_word=True)), 1)

    def test_replace_all_keeps_replacement_literal(self) -> None:
        new_text, count = search_replace.replace_all("a b a", "a", r"\1 \g<0> $&")
        self.assertEqual(new_text, r"\1 \g<0> $& b \1 \g<0> $&")
        self.assertEqual(count, 2)

    # ------------------------------------------------------------------
    # Türkçe büyük/küçük harf duyarlılığı — NFR-03
    # ------------------------------------------------------------------
    def test_turkish_dotted_and_dotless_i_are_distinct(self) -> None:
        text = "İstanbul istanbul Istanbul ıstanbul"
        found = [m.start for m in search_replace.find_all(text, "istanbul")]
        self.assertEqual(found, [0, 9])
        found = [m.start for m in search_replace.find_all(text, "ISTANBUL")]
        self.assertEqual(found, [18, 27])

    def test_turkish_letters_case_insensitive(self) -> None:
        text = "ŞEKER şeker Şeker seker"
        self.assertEqual(len(search_replace.find_all(text, "şeker")), 3)
        self.assertEqual(len(search_replace.find_all(text, "şeker", case_sensitive=True)), 1)

    def test_decomposed_letter_is_not_split(self) -> None:
        text = "şeker sus"  # "ş" harfi "s" + birleşik çengel olarak yazılmış
        self.assertEqual(len(search_replace.find_all(text, "s")), 2)
        matches = search_replace.find_all(text, "şeker")
        self.assertEqual([(m.start, m.end) for m in matches], [(0, 6)])

    # ------------------------------------------------------------------
    # Konum, sarma ve sayma — FR-08 / FR-09
    # ------------------------------------------------------------------
    def test_line_and_column_across_lines(self) -> None:
        matches = search_replace.find_all("x\n\nab x\nx", "x")
        self.assertEqual([(m.line, m.column) for m in matches], [(1, 1), (3, 4), (4, 1)])

    def test_no_wrap_returns_none_at_document_edges(self) -> None:
        text = "bir iki bir"
        self.assertIsNone(search_replace.find_next(text, "bir", start_index=9, wrap=False))
        self.assertIsNone(search_replace.find_previous(text, "bir", start_index=0, wrap=False))

    def test_find_previous_returns_nearest_match_before_cursor(self) -> None:
        match = search_replace.find_previous("ab ab ab", "ab", start_index=6)
        self.assertEqual(match.start, 3)

    def test_search_in_empty_text(self) -> None:
        self.assertEqual(search_replace.find_all("", "a"), [])
        self.assertIsNone(search_replace.find_next("", "a"))
        self.assertIsNone(search_replace.find_previous("", "a"))
        self.assertEqual(search_replace.replace_all("", "a", "b"), ("", 0))

    def test_count_matches_agrees_with_find_all(self) -> None:
        text = "Kedi kedi KEDİ kediler şek"
        for query, whole in (("kedi", False), ("kedi", True), ("ş", False), ("", False)):
            with self.subTest(query=query, whole_word=whole):
                self.assertEqual(
                    search_replace.count_matches(text, query, whole_word=whole),
                    len(search_replace.find_all(text, query, whole_word=whole)),
                )

    def test_find_all_limit(self) -> None:
        self.assertEqual(len(search_replace.find_all("a a a a", "a", limit=2)), 2)
        self.assertEqual(search_replace.find_all("a a", "a", limit=0), [])

    def test_replace_one_rejects_invalid_range(self) -> None:
        bad = SearchMatch(start=5, end=2, line=1, column=6)
        with self.assertRaises(ValueError):
            search_replace.replace_one("kısa", bad, "x")
        outside = SearchMatch(start=0, end=99, line=1, column=1)
        with self.assertRaises(ValueError):
            search_replace.replace_one("kısa", outside, "x")


if __name__ == "__main__":
    unittest.main()
