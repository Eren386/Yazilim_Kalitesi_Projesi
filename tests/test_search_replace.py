"""Bul ve Değiştir birim testleri (Modül 4)."""

import unittest

from src.core import search_replace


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

    # TODO (Modül 4): Regex özel karakterleri (örn. "a+b", "[test]", "(1)") içeren aramalar için test ekle.


if __name__ == "__main__":
    unittest.main()
