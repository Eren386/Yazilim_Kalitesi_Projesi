"""Metin dönüştürme, satır işlemleri ve istatistik hesaplama (Modül 2)."""

import math

from src.core.models import InvalidLineNumberError, TextStats

WORDS_PER_MINUTE = 200


def compute_stats(text: str) -> TextStats:
    """Metin için karakter, kelime, satır sayısı ve tahmini okuma süresini hesaplar."""
    if text == "":
        return TextStats(
            char_count=0,
            char_count_no_spaces=0,
            word_count=0,
            line_count=0,
            reading_time_seconds=0,
        )

    char_count = len(text)
    char_count_no_spaces = sum(1 for ch in text if not ch.isspace())
    words = text.split()
    word_count = len(words)
    line_count = text.count("\n") + 1
    reading_time_seconds = (
        math.ceil((word_count / WORDS_PER_MINUTE) * 60) if word_count > 0 else 0
    )

    return TextStats(
        char_count=char_count,
        char_count_no_spaces=char_count_no_spaces,
        word_count=word_count,
        line_count=line_count,
        reading_time_seconds=reading_time_seconds,
    )


def to_uppercase(text: str) -> str:
    """Metni büyük harfe çevirir."""
    # TODO (Modül 2): Türkçe karakter duyarlı i->İ, ı->I dönüşümü eklenebilir.
    return text.upper()


def to_lowercase(text: str) -> str:
    """Metni küçük harfe çevirir."""
    # TODO (Modül 2): Türkçe karakter duyarlı İ->i, I->ı dönüşümü eklenebilir.
    return text.lower()


def to_titlecase(text: str) -> str:
    """Her kelimenin ilk harfini büyük yapar."""
    return text.title()


def sort_lines(text: str, reverse: bool = False) -> str:
    """Metindeki satırları alfabetik olarak sıralar."""
    if text == "":
        return ""
    lines = text.splitlines()
    return "\n".join(sorted(lines, reverse=reverse))


def remove_empty_lines(text: str) -> str:
    """Tamamen boş veya yalnızca boşluk içeren satırları kaldırır."""
    if text == "":
        return ""
    lines = [line for line in text.splitlines() if line.strip() != ""]
    return "\n".join(lines)


def trim_trailing_whitespace(text: str) -> str:
    """Her satırın sonundaki gereksiz boşluk ve sekme karakterlerini temizler."""
    if text == "":
        return ""
    return "\n".join(line.rstrip() for line in text.splitlines())


def validate_line_number(text: str, line_number: int) -> int:
    """Satıra git işlemi için satır numarasını [1, max_line] aralığında doğrular."""
    max_line = max(1, text.count("\n") + 1)
    if line_number < 1 or line_number > max_line:
        raise InvalidLineNumberError(
            f"Satır numarası 1 ile {max_line} arasında olmalıdır (girilen: {line_number})."
        )
    return line_number
