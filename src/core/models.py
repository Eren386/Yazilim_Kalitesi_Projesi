"""Paylaşılan veri sözleşmeleri, sabitler ve özel hata sınıfları.

Tüm modüller (Dosya, Metin, Arayüz, Test) bu dosyadaki tiplere ve
sınırlara bağlı kalarak geliştirme yapar.
"""

from dataclasses import dataclass, field
from typing import Optional

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
MIN_FONT_SIZE = 8
MAX_FONT_SIZE = 48
DEFAULT_FONT_SIZE = 12
MAX_RECENT_FILES = 5


class FileTooLargeError(Exception):
    """Açılmak istenen dosya MAX_FILE_SIZE_BYTES sınırını aştığında fırlatılır."""


class FileEncodingError(Exception):
    """Dosya UTF-8 olarak çözümlenemediğinde fırlatılır."""


class InvalidLineNumberError(ValueError):
    """Satıra git işleminde geçersiz satır numarası verildiğinde fırlatılır."""


@dataclass
class DocumentState:
    """Açık belgenin durumunu temsil eder."""

    file_path: Optional[str] = None
    content: str = ""
    is_dirty: bool = False
    encoding: str = "utf-8"


@dataclass
class SearchMatch:
    """Metin içi arama sonucunun konumunu temsil eder."""

    start: int
    end: int
    line: int
    column: int


@dataclass
class TextStats:
    """Metne ait canlı istatistikleri tutar."""

    char_count: int
    char_count_no_spaces: int
    word_count: int
    line_count: int
    reading_time_seconds: int


@dataclass
class AppSettings:
    """Kullanıcı arayüzü ve uygulama tercihlerini tutar."""

    theme: str = "light"
    font_family: str = "Consolas"
    font_size: int = DEFAULT_FONT_SIZE
    word_wrap: bool = True
    show_line_numbers: bool = True
    recent_files: list[str] = field(default_factory=list)
