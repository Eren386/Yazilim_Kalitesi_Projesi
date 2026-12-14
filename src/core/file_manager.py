"""Dosya açma, kaydetme ve belge durumu yönetimi (Modül 1)."""

import os

from src.core.models import (
    MAX_FILE_SIZE_BYTES,
    DocumentState,
    FileEncodingError,
    FileTooLargeError,
)


def new_document() -> DocumentState:
    """Yeni, boş ve kaydedilmemiş değişiklik içermeyen belge oluşturur."""
    return DocumentState(file_path=None, content="", is_dirty=False, encoding="utf-8")


def validate_file_size(file_path: str) -> int:
    """Dosya varlığını ve boyut sınırını doğrular, bayt cinsinden boyutu döndürür."""
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Dosya bulunamadı: {file_path}")

    size = os.path.getsize(file_path)
    if size > MAX_FILE_SIZE_BYTES:
        raise FileTooLargeError(
            f"Dosya boyutu ({size} bayt) maksimum sınırı ({MAX_FILE_SIZE_BYTES} bayt) aşıyor."
        )
    return size


def open_file(file_path: str) -> DocumentState:
    """Dosyayı boyut ve UTF-8 kodlaması açısından doğrulayıp okur."""
    validate_file_size(file_path)
    try:
        with open(file_path, "r", encoding="utf-8") as handle:
            content = handle.read()
    except UnicodeDecodeError as exc:
        raise FileEncodingError(
            f"Dosya UTF-8 biçiminde okunamadı: {file_path}"
        ) from exc

    # TODO (Modül 1): UTF-8-SIG (BOM) ve CRLF/LF satır sonu normalizasyonu eklenebilir.
    return DocumentState(
        file_path=os.path.abspath(file_path),
        content=content,
        is_dirty=False,
        encoding="utf-8",
    )


def save_file(state: DocumentState, content: str) -> DocumentState:
    """Mevcut dosya yoluna içeriği UTF-8 olarak kaydeder."""
    if not state.file_path:
        raise ValueError("Kaydedilecek dosya yolu tanımlı değil; Farklı Kaydet kullanın.")

    # TODO (Modül 1): Geçici dosya üzerinden atomik yazma ve otomatik taslak yedekleme eklenebilir.
    with open(state.file_path, "w", encoding="utf-8") as handle:
        handle.write(content)

    return DocumentState(
        file_path=state.file_path,
        content=content,
        is_dirty=False,
        encoding=state.encoding,
    )


def save_file_as(file_path: str, content: str) -> DocumentState:
    """İçeriği belirtilen yeni dosya yoluna UTF-8 olarak kaydeder."""
    abs_path = os.path.abspath(file_path)
    parent = os.path.dirname(abs_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(abs_path, "w", encoding="utf-8") as handle:
        handle.write(content)

    return DocumentState(
        file_path=abs_path,
        content=content,
        is_dirty=False,
        encoding="utf-8",
    )
