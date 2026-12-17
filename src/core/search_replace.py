"""Bul ve Değiştir iş mantığı (Modül 2)."""

import re
import unicodedata
from bisect import bisect_right
from collections.abc import Iterator
from typing import Optional

from src.core.models import SearchMatch

# re.IGNORECASE bu dört harfi birbirine eşler; Türkçede i/İ ve ı/I ayrıdır.
_TR_I_CLASSES = {
    "i": "(?-i:[iİ])",
    "İ": "(?-i:[iİ])",
    "ı": "(?-i:[ıI])",
    "I": "(?-i:[ıI])",
}

# NFD yazımda "ş" = "s" + U+0327.
_MARKS = "̀-ͯ᪰-᫿᷀-᷿⃐-⃿︠-︯"
_COMBINING_RUN = re.compile(f"[^{_MARKS}][{_MARKS}]+", re.DOTALL)
_MARK_CHAR = re.compile(f"[{_MARKS}]")
_MARK_RANGES = ((0x0300, 0x036F), (0x1AB0, 0x1AFF), (0x1DC0, 0x1DFF), (0x20D0, 0x20FF), (0xFE20, 0xFE2F))
_MARK_SET = frozenset(chr(c) for first, last in _MARK_RANGES for c in range(first, last + 1))


class _NormalizedView:
    """Metnin NFC görünümü ve özgün metinle iki yönlü konum eşlemesi."""

    __slots__ = ("text", "_norm_starts", "_orig_starts", "_norm_lens", "_orig_lens")

    def __init__(self, original: str) -> None:
        self._norm_starts: list[int] = []
        self._orig_starts: list[int] = []
        self._norm_lens: list[int] = []
        self._orig_lens: list[int] = []
        if unicodedata.is_normalized("NFC", original):
            self.text = original
            return

        parts: list[str] = []
        last = 0
        shift = 0
        for run in _COMBINING_RUN.finditer(original):
            cluster = run.group(0)
            composed = unicodedata.normalize("NFC", cluster)
            if composed == cluster:
                continue
            start, end = run.span()
            parts.append(original[last:start])
            parts.append(composed)
            self._norm_starts.append(start + shift)
            self._orig_starts.append(start)
            self._norm_lens.append(len(composed))
            self._orig_lens.append(end - start)
            shift += len(composed) - (end - start)
            last = end
        parts.append(original[last:])
        self.text = "".join(parts)

    def to_original(self, index: int) -> int:
        i = bisect_right(self._norm_starts, index) - 1
        if i < 0:
            return index
        norm_start, norm_len = self._norm_starts[i], self._norm_lens[i]
        orig_start, orig_len = self._orig_starts[i], self._orig_lens[i]
        if index < norm_start + norm_len:
            return orig_start
        return orig_start + orig_len + (index - norm_start - norm_len)

    def to_normalized(self, index: int) -> int:
        i = bisect_right(self._orig_starts, index) - 1
        if i < 0:
            return index
        norm_start, norm_len = self._norm_starts[i], self._norm_lens[i]
        orig_start, orig_len = self._orig_starts[i], self._orig_lens[i]
        if index == orig_start:
            return norm_start
        # eşdeğer-mutant: `<` -> `<=`; tam sınırda iki dal da norm_start + norm_len verir.
        if index < orig_start + orig_len:
            return norm_start + norm_len
        return norm_start + norm_len + (index - orig_start - orig_len)


def _query_to_regex(query: str, case_sensitive: bool) -> str:
    """Arama metnini kaçışlayıp düz metin kalıbına çevirir (ReDoS'a karşı)."""
    if case_sensitive:
        return re.escape(query)
    return "".join(_TR_I_CLASSES.get(ch) or re.escape(ch) for ch in query)


def _compile_pattern(query: str, case_sensitive: bool, whole_word: bool) -> re.Pattern[str]:
    body = _query_to_regex(query, case_sensitive)
    if whole_word:
        # \b yerine: "(1)" gibi aramalarda da çalışır.
        body = rf"(?<!\w){body}(?!\w)"
    # eşdeğer-mutant: 0 -> 1; 1 değerli bayrak düz metin aramasını etkilemez.
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.compile(body, flags)


def _prepare(
    text: str, query: str, case_sensitive: bool, whole_word: bool
) -> tuple[re.Pattern[str], _NormalizedView]:
    pattern = _compile_pattern(unicodedata.normalize("NFC", query), case_sensitive, whole_word)
    return pattern, _NormalizedView(text)


def _is_plain(view: _NormalizedView, text: str) -> bool:
    """Metin NFC ve birleşik işaretsizse True (indeks eşlemesi gerekmez)."""
    # eşdeğer-mutant: `is` -> `is not`; işaretsiz metinde görünüm içerikçe metne eşittir.
    same_text = view.text is text
    return same_text and _MARK_CHAR.search(text) is None


def _iter_spans(
    text: str,
    query: str,
    case_sensitive: bool,
    whole_word: bool,
    start_index: int = 0,
) -> Iterator[tuple[int, int]]:
    """Eşleşmeleri özgün metin indeksleriyle (başlangıç, bitiş) olarak, tembel üretir."""
    if not query:
        return
    pattern, view = _prepare(text, query, case_sensitive, whole_word)
    haystack = view.text
    size = len(haystack)
    for match in pattern.finditer(haystack, view.to_normalized(max(0, start_index))):
        start, end = match.span()
        # "s" araması ayrışmış "ş" içinde eşleşmemeli.
        if end < size and haystack[end] in _MARK_SET:
            continue
        yield view.to_original(start), view.to_original(end)


def _index_to_line_col(text: str, index: int) -> tuple[int, int]:
    """0-tabanlı karakter indeksini 1-tabanlı (satır, sütun) bilgisine çevirir."""
    line = text.count("\n", 0, index) + 1
    last_newline = text.rfind("\n", 0, index)
    column = index - last_newline
    return line, column


def _make_match(text: str, span: tuple[int, int]) -> SearchMatch:
    line, column = _index_to_line_col(text, span[0])
    return SearchMatch(start=span[0], end=span[1], line=line, column=column)


def count_matches(
    text: str,
    query: str,
    case_sensitive: bool = False,
    whole_word: bool = False,
) -> int:
    """Eşleşme sayısını, SearchMatch nesneleri ve satır/sütun hesabı olmadan bulur."""
    if not query:
        return 0
    pattern, view = _prepare(text, query, case_sensitive, whole_word)
    if _is_plain(view, text):
        return sum(1 for _ in pattern.finditer(text))
    return sum(1 for _ in _iter_spans(text, query, case_sensitive, whole_word))


def find_all(
    text: str,
    query: str,
    case_sensitive: bool = False,
    whole_word: bool = False,
    limit: Optional[int] = None,
) -> list[SearchMatch]:
    """Metin içindeki eşleşmeleri 1-tabanlı satır/sütun bilgisiyle döndürür."""
    matches: list[SearchMatch] = []
    if limit is not None and limit <= 0:
        return matches

    # Artımlı hesap: her eşleşmede baştan saymak karesel olurdu.
    scanned_until = 0
    line = 1
    line_start = 0
    for start, end in _iter_spans(text, query, case_sensitive, whole_word):
        newlines = text.count("\n", scanned_until, start)
        if newlines:
            line += newlines
            line_start = text.rfind("\n", scanned_until, start) + 1
        scanned_until = start
        matches.append(
            SearchMatch(start=start, end=end, line=line, column=start - line_start + 1)
        )
        if len(matches) == limit:
            break
    return matches


def find_next(
    text: str,
    query: str,
    start_index: int = 0,
    case_sensitive: bool = False,
    whole_word: bool = False,
    wrap: bool = True,
) -> Optional[SearchMatch]:
    """start_index konumunda veya sonrasında başlayan ilk eşleşmeyi bulur."""
    for span in _iter_spans(text, query, case_sensitive, whole_word, start_index):
        return _make_match(text, span)
    # eşdeğer-mutant: `>` -> `>=`; 0'dan ikinci tarama da sonuçsuzdur (yalnızca performans).
    if wrap and start_index > 0:
        for span in _iter_spans(text, query, case_sensitive, whole_word):
            return _make_match(text, span)
    return None


def find_previous(
    text: str,
    query: str,
    start_index: int = 0,
    case_sensitive: bool = False,
    whole_word: bool = False,
    wrap: bool = True,
) -> Optional[SearchMatch]:
    """start_index konumundan önce başlayan en yakın eşleşmeyi bulur."""
    before: Optional[tuple[int, int]] = None
    last: Optional[tuple[int, int]] = None
    for span in _iter_spans(text, query, case_sensitive, whole_word):
        if span[0] < start_index:
            before = span
        # eşdeğer-mutant: `or` -> `and`; erken çıkış sonucu değil yalnızca süreyi etkiler.
        elif before is not None or not wrap:
            break
        last = span
    result = before if before is not None else (last if wrap else None)
    return _make_match(text, result) if result is not None else None


def replace_one(text: str, match: SearchMatch, replacement: str) -> str:
    """Verilen tek eşleşmeyi replacement metniyle değiştirir."""
    if match.start < 0 or match.end > len(text) or match.start > match.end:
        raise ValueError("Geçersiz SearchMatch aralığı.")
    return text[: match.start] + replacement + text[match.end :]


def replace_all(
    text: str,
    query: str,
    replacement: str,
    case_sensitive: bool = False,
    whole_word: bool = False,
) -> tuple[str, int]:
    """Tüm eşleşmeleri değiştirir; (yeni_metin, değişiklik_sayısı) döndürür."""
    if not query:
        return text, 0
    pattern, view = _prepare(text, query, case_sensitive, whole_word)
    if _is_plain(view, text):
        # Ters bölü ikilenince replacement düz metin kalır.
        return pattern.subn(replacement.replace("\\", "\\\\"), text)
    pieces: list[str] = []
    last = 0
    count = 0
    for start, end in _iter_spans(text, query, case_sensitive, whole_word):
        pieces.append(text[last:start])
        pieces.append(replacement)
        last = end
        count += 1
    if count == 0:
        return text, 0
    pieces.append(text[last:])
    return "".join(pieces), count
