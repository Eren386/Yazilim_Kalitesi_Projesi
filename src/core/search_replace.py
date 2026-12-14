"""Bul ve Değiştir iş mantığı (Modül 2)."""

import re
from typing import Optional

from src.core.models import SearchMatch


def _compile_pattern(
    query: str, case_sensitive: bool = False, whole_word: bool = False
) -> re.Pattern[str]:
    escaped = re.escape(query)
    if whole_word:
        escaped = rf"\b{escaped}\b"
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.compile(escaped, flags)


def _index_to_line_col(text: str, index: int) -> tuple[int, int]:
    """0-tabanlı karakter indeksini 1-tabanlı (satır, sütun) bilgisine çevirir."""
    prefix = text[:index]
    line = prefix.count("\n") + 1
    last_newline = prefix.rfind("\n")
    column = index - last_newline
    return line, column


def find_all(
    text: str,
    query: str,
    case_sensitive: bool = False,
    whole_word: bool = False,
) -> list[SearchMatch]:
    """Metin içindeki tüm eşleşmeleri 1-tabanlı satır/sütun bilgisiyle döndürür."""
    if not query:
        return []

    pattern = _compile_pattern(query, case_sensitive=case_sensitive, whole_word=whole_word)
    matches: list[SearchMatch] = []
    for match in pattern.finditer(text):
        line, column = _index_to_line_col(text, match.start())
        matches.append(
            SearchMatch(
                start=match.start(),
                end=match.end(),
                line=line,
                column=column,
            )
        )
    return matches


def find_next(
    text: str,
    query: str,
    start_index: int = 0,
    case_sensitive: bool = False,
    whole_word: bool = False,
    wrap: bool = True,
) -> Optional[SearchMatch]:
    """start_index konumundan sonraki ilk eşleşmeyi bulur; wrap=True ise başa sarar."""
    matches = find_all(text, query, case_sensitive=case_sensitive, whole_word=whole_word)
    if not matches:
        return None

    for item in matches:
        if item.start >= start_index:
            return item

    return matches[0] if wrap else None


def find_previous(
    text: str,
    query: str,
    start_index: int = 0,
    case_sensitive: bool = False,
    whole_word: bool = False,
    wrap: bool = True,
) -> Optional[SearchMatch]:
    """start_index konumundan önceki en yakın eşleşmeyi bulur; wrap=True ise sona sarar."""
    matches = find_all(text, query, case_sensitive=case_sensitive, whole_word=whole_word)
    if not matches:
        return None

    for item in reversed(matches):
        if item.start < start_index:
            return item

    return matches[-1] if wrap else None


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

    # TODO (Modül 2): Türkçe İ/ı büyük-küçük harf duyarlılığı ve çakışan eşleşme seçenekleri eklenebilir.
    pattern = _compile_pattern(query, case_sensitive=case_sensitive, whole_word=whole_word)
    return pattern.subn(lambda _m: replacement, text)
