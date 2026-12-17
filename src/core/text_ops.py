"""Metin dönüştürme, satır işlemleri ve istatistik hesaplama (Modül 2)."""

import math
import re
import unicodedata
from bisect import bisect_left
from dataclasses import dataclass
from typing import Optional

from src.core.models import InvalidLineNumberError, TextStats

WORDS_PER_MINUTE = 200

_W = r"\w[\w\u0300-\u036f]*"
_WORD_PATTERN = re.compile(rf"{_W}(?:['\u2019]{_W})*")

# str.title() ile farklı sonuç verebilecek karakterler kesin yola gider.
_TITLE_UNSAFE = re.compile(
    "[\u00aa\u00b5\u00ba\u00df\u0149\u0300-\u036f\u24b6-\u24e9]|[\u0180-\U0010ffff](?<=\\w)"
)
_WORD_START_I = re.compile(r"i(?<!\wi)(?<!\w['\u2019]i)")
# "3Üncü" ve "Türkiye'Nin" gibi fazladan büyütmeler geri alınır.
_TITLE_OVERCAPITALIZED = re.compile(r"[0-9_'\u2019](?:(?<=[0-9_])|(?<=\w['\u2019]))[^\W0-9_]")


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
    words = text.split()
    char_count_no_spaces = sum(map(len, words))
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


# Python'un upper()/lower() sonucu i/İ ve ı/I için yanlıştır; bu harfler elle eşlenir.
def to_uppercase(text: str) -> str:
    """Metni Türkçe kurallarına göre büyük harfe çevirir (i -> İ, ı -> I)."""
    return text.replace("i", "İ").replace("ı", "I").upper()


def to_lowercase(text: str) -> str:
    """Metni Türkçe kurallarına göre küçük harfe çevirir (İ -> i, I -> ı)."""
    return text.replace("I", "ı").replace("İ", "i").lower()


def _title_word(match: re.Match[str]) -> str:
    word = match.group(0)
    return to_uppercase(word[0]) + to_lowercase(word[1:])


def _titlecase_exact(text: str) -> str:
    """Kesin yol: her kelime için ayrı dönüşüm (her karakterde doğru, ama yavaş)."""
    return _WORD_PATTERN.sub(_title_word, text)


def to_titlecase(text: str) -> str:
    """Her kelimenin ilk harfini büyük, kalanını küçük yapar (Türkçe duyarlı)."""
    lowered = to_lowercase(text)
    if _TITLE_UNSAFE.search(lowered):
        return _titlecase_exact(text)
    titled = _WORD_START_I.sub("İ", lowered).title()
    return _TITLE_OVERCAPITALIZED.sub(
        lambda m: m.group()[:-1] + lowered[m.end() - 1], titled
    )


def _split_lines(text: str) -> tuple[list[str], bool]:
    r"""Metni yalnızca "\n" karakterinden böler; sondaki satır sonunu ayrıca bildirir."""
    ends_with_newline = text.endswith("\n")
    body = text[:-1] if ends_with_newline else text
    return body.split("\n"), ends_with_newline


def _join_lines(lines: list[str], ends_with_newline: bool) -> str:
    """_split_lines ile ayrılan satırları birleştirir; sondaki satır sonunu korur."""
    if not lines:
        return ""
    return "\n".join(lines) + ("\n" if ends_with_newline else "")


# "ç" anahtarda "c" + en büyük karakter olur: c < ç < d. "ı" ise "i" yerine geçer.
_AFTER = "\U0010ffff"
_SORT_KEY_REPLACEMENTS = (
    ("\u00ee", "i"), ("\u00e2", "a"), ("\u00fb", "u"),
    ("i", "i" + _AFTER), ("ı", "i"),  # sıra önemli: önce "i", sonra "ı"
    ("ç", "c" + _AFTER), ("ğ", "g" + _AFTER), ("ö", "o" + _AFTER),
    ("ş", "s" + _AFTER), ("ü", "u" + _AFTER),
)


def _turkish_sort_key(text: str) -> str:
    """Türk alfabesine göre, büyük/küçük harf ayırmadan karşılaştırılabilen anahtar üretir."""
    key = to_lowercase(unicodedata.normalize("NFC", text))
    for letter, replacement in _SORT_KEY_REPLACEMENTS:
        key = key.replace(letter, replacement)
    return key


def sort_lines(text: str, reverse: bool = False) -> str:
    """Satırları Türk alfabesine göre sıralar (c < ç < d, ı < i, büyük/küçük harf eşit)."""
    if text == "":
        return ""
    lines, ends_with_newline = _split_lines(text)
    keys = _turkish_sort_key(text).split("\n")
    order = sorted(range(len(lines)), key=keys.__getitem__, reverse=reverse)
    return _join_lines([lines[i] for i in order], ends_with_newline)


def remove_empty_lines(text: str) -> str:
    """Tamamen boş veya yalnızca boşluk içeren satırları kaldırır."""
    if text == "":
        return ""
    lines, ends_with_newline = _split_lines(text)
    return _join_lines([line for line in lines if line.strip() != ""], ends_with_newline)


def remove_duplicate_lines(text: str) -> str:
    """Tekrar eden satırları, ilk görüldükleri sırayı koruyarak kaldırır."""
    if text == "":
        return ""
    lines, ends_with_newline = _split_lines(text)
    seen: set[str] = set()
    result: list[str] = []
    for line in lines:
        if line.strip() == "":
            result.append(line)
            continue
        if line in seen:
            continue
        seen.add(line)
        result.append(line)
    return _join_lines(result, ends_with_newline)


def trim_trailing_whitespace(text: str) -> str:
    r"""Her satırın sonundaki boşluk ve sekme karakterlerini temizler (FR-15)."""
    if text == "":
        return ""
    lines, ends_with_newline = _split_lines(text)
    return _join_lines([line.rstrip(" \t") for line in lines], ends_with_newline)


def validate_line_number(text: str, line_number: int) -> int:
    """Satıra git işlemi için satır numarasını [1, max_line] aralığında doğrular."""
    max_line = max(1, text.count("\n") + 1)
    if line_number < 1 or line_number > max_line:
        raise InvalidLineNumberError(
            f"Satır numarası 1 ile {max_line} arasında olmalıdır (girilen: {line_number})."
        )
    return line_number


# Tk 8.6, emoji gibi U+FFFF üstü karakterleri 2 birim sayar.
_ASTRAL = re.compile("[\U00010000-\U0010ffff]")


def tk_column_to_python(line_text: str, tk_column: int, astral_width: int = 1) -> int:
    """Bir satırdaki Tk sütununu (0-tabanlı) Python sütununa (0-tabanlı) çevirir."""
    if astral_width == 1 or not _ASTRAL.search(line_text):
        return max(0, min(tk_column, len(line_text)))
    units = 0
    for i, ch in enumerate(line_text):
        if units >= tk_column:
            return i
        units += astral_width if ord(ch) > 0xFFFF else 1
    return len(line_text)


def _line_start(text: str, line: int) -> int:
    """1-tabanlı `line` satırının başladığı indeks; satır yoksa son satırın başı."""
    if line <= 1:
        return 0
    match = re.match(r"(?:[^\n]*\n){%d}" % (line - 1), text)
    return match.end() if match else text.rfind("\n") + 1


def tk_index_to_python(text: str, tk_index: str, astral_width: int = 1) -> int:
    """Tk "satır.sütun" indeksini Python karakter indeksine çevirir."""
    line_str, col_str = tk_index.split(".")
    line_start = _line_start(text, int(line_str))
    line_end = text.find("\n", line_start)
    if line_end == -1:
        line_end = len(text)
    return line_start + tk_column_to_python(text[line_start:line_end], int(col_str), astral_width)


class TkIndexMapper:
    """Bir metin için Python indekslerini Tk "satır.sütun" indekslerine çevirir."""

    def __init__(self, text: str, astral_width: int = 1) -> None:
        self._text = text
        self._width = astral_width
        self._astral: list[int] = []
        self._scanned = 0

    def _scan_until(self, index: int) -> None:
        if index > self._scanned:
            self._astral.extend(m.start() for m in _ASTRAL.finditer(self._text, self._scanned, index))
            self._scanned = index

    def to_tk(self, index: int, line: int, column: int) -> str:
        """1-tabanlı (line, column) konumundaki Python indeksini Tk indeksine çevirir."""
        tk_column = column - 1
        if self._width > 1:
            self._scan_until(index)
            line_start = index - tk_column
            astral_before = bisect_left(self._astral, index) - bisect_left(
                self._astral, line_start
            )
            tk_column += (self._width - 1) * astral_before
        return f"{line}.{tk_column}"

    def span_to_tk(self, start: int, end: int, line: int, column: int) -> tuple[str, str]:
        """[start, end) aralığını (başlangıç, bitiş) Tk indekslerine çevirir."""
        segment = self._text[start:end]
        newlines = segment.count("\n")
        if newlines == 0:
            end_line, end_column = line, column + len(segment)
        else:
            end_line = line + newlines
            end_column = len(segment) - segment.rfind("\n")
        return self.to_tk(start, line, column), self.to_tk(end, end_line, end_column)

    def from_tk(self, tk_index: str) -> int:
        """Tk "satır.sütun" indeksini Python karakter indeksine çevirir."""
        return tk_index_to_python(self._text, tk_index, self._width)


@dataclass(frozen=True)
class SuspiciousChar:
    """Metinde görünmeyen veya göründüğünden farklı davranan bir karakter."""

    index: int
    line: int
    column: int
    char: str
    code: str  # "U+202E" biçiminde
    name: str  # Unicode adı
    kind: str  # Türkçe kategori adı


KIND_BIDI = "yön denetimi"
KIND_INVISIBLE = "görünmez karakter"
KIND_SPACE = "farklı boşluk"
KIND_CONTROL = "kontrol karakteri"
KIND_HOMOGLYPH = "benzer harf (karışık alfabe)"

# Trojan Source (CVE-2021-42574)
_BIDI_CHARS = frozenset("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u200e\u200f\u061c")
_ZWJ = "\u200d"
_ZERO_WIDTH_JOINERS = frozenset("\u200c\u200d")
_EMOJI_VARIATION_SELECTORS = frozenset("\ufe0e\ufe0f")

_SUSPICIOUS_CANDIDATES = re.compile(
    "["
    "\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f"  # kontrol karakterleri (ANSI kaçış \x1b dahil)
    "\u00a0\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180e"
    "\u2000-\u200f\u2028-\u202f\u205f-\u206f\u3000\u3164\ufeff\uffa0\ufff9-\ufffb"
    "\U000e0000-\U000e007f"  # Unicode etiket karakterleri ("ASCII smuggling")
    "\U000e0100-\U000e01ef"  # ek varyasyon seçicileri (gizli veri taşıma)
    "]"
)
_GREEK_CYRILLIC = re.compile("[\u0370-\u03ff\u0400-\u04ff]")
_LATIN_LETTER = re.compile("[A-Za-z\u00c0-\u024f]")
_WORD = re.compile(r"\w+")


def _classify(text: str, index: int) -> Optional[str]:
    ch = text[index]
    if ch in _BIDI_CHARS:
        return KIND_BIDI
    if ch in _ZERO_WIDTH_JOINERS:
        # Emoji dizilerindeki birleştiriciler meşrudur.
        prev_index = index - 1
        if prev_index >= 0 and text[prev_index] in _EMOJI_VARIATION_SELECTORS:
            prev_index -= 1
        prev = text[prev_index] if prev_index >= 0 else ""
        if ch == _ZWJ and prev and (ord(prev) > 0xFFFF or unicodedata.category(prev) == "So"):
            return None
        return KIND_INVISIBLE
    category = unicodedata.category(ch)
    if category == "Cc":
        return KIND_CONTROL
    if category == "Zs":
        return KIND_SPACE
    return KIND_INVISIBLE


def find_suspicious_chars(text: str) -> list[SuspiciousChar]:
    """Görünmez, yön değiştiren veya Latin harfi taklit eden karakterleri listeler."""
    found: dict[int, str] = {}
    for match in _SUSPICIOUS_CANDIDATES.finditer(text):
        kind = _classify(text, match.start())
        if kind is not None:
            found[match.start()] = kind

    if _GREEK_CYRILLIC.search(text):
        for word in _WORD.finditer(text):
            token = word.group(0)
            if _LATIN_LETTER.search(token) and _GREEK_CYRILLIC.search(token):
                for ch_match in _GREEK_CYRILLIC.finditer(token):
                    found[word.start() + ch_match.start()] = KIND_HOMOGLYPH

    results: list[SuspiciousChar] = []
    line = 1
    line_start = 0
    scanned_until = 0
    for index in sorted(found):
        newlines = text.count("\n", scanned_until, index)
        if newlines:
            line += newlines
            line_start = text.rfind("\n", scanned_until, index) + 1
        scanned_until = index
        ch = text[index]
        results.append(
            SuspiciousChar(
                index=index,
                line=line,
                column=index - line_start + 1,
                char=ch,
                code=f"U+{ord(ch):04X}",
                name=unicodedata.name(ch, "ADSIZ KARAKTER"),
                kind=found[index],
            )
        )
    return results
