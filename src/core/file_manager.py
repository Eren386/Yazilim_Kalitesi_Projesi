"""Dosya açma, kaydetme ve belge durumu yönetimi (Modül 1)."""

import os
import tempfile

from src.core.models import (
    MAX_FILE_SIZE_BYTES,
    DocumentState,
    FileEncodingError,
    FileTooLargeError,
)

UTF8_BOM = b"\xef\xbb\xbf"
VALID_ENCODINGS = {"utf-8", "utf-8-sig"}


def _normalize_line_endings(content: str) -> str:
    """CRLF ve tekil CR satır sonlarını LF (\n) biçimine dönüştürür."""
    return content.replace("\r\n", "\n").replace("\r", "\n")


def _atomic_write_text(
    file_path: str, content: str, encoding: str = "utf-8"
) -> None:
    """Geçici dosya ve os.replace kullanarak dosyayı atomik biçimde diske yazar."""
    abs_path = os.path.abspath(file_path)
    parent = os.path.dirname(abs_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding=encoding,
            newline="\n",
            dir=parent or ".",
            prefix=".asyatext_",
            suffix=".tmp",
            delete=False,
        ) as tmp_handle:
            tmp_path = tmp_handle.name
            tmp_handle.write(content)
            tmp_handle.flush()
            os.fsync(tmp_handle.fileno())

        os.replace(tmp_path, abs_path)
    except Exception:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise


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
    """Dosyayı boyut, ikili veri ve UTF-8/UTF-8-SIG kodlaması açısından doğrulayıp okur."""
    validate_file_size(file_path)

    with open(file_path, "rb") as handle:
        raw = handle.read()

    if b"\x00" in raw:
        raise FileEncodingError(f"İkili dosya açılamaz: {file_path}")

    has_bom = raw.startswith(UTF8_BOM)
    encoding = "utf-8-sig" if has_bom else "utf-8"

    try:
        content = raw.decode(encoding)
    except UnicodeDecodeError as exc:
        raise FileEncodingError(
            f"Dosya UTF-8 biçiminde okunamadı: {file_path}"
        ) from exc

    normalized = _normalize_line_endings(content)
    return DocumentState(
        file_path=os.path.abspath(file_path),
        content=normalized,
        is_dirty=False,
        encoding=encoding,
    )


def save_file(state: DocumentState, content: str) -> DocumentState:
    """Mevcut dosya yoluna içeriği atomik biçimde kaydeder."""
    if not state.file_path:
        raise ValueError("Kaydedilecek dosya yolu tanımlı değil; Farklı Kaydet kullanın.")

    encoding = state.encoding if state.encoding in VALID_ENCODINGS else "utf-8"
    abs_path = os.path.abspath(state.file_path)
    _atomic_write_text(abs_path, content, encoding=encoding)

    return DocumentState(
        file_path=abs_path,
        content=content,
        is_dirty=False,
        encoding=encoding,
    )


def save_file_as(file_path: str, content: str) -> DocumentState:
    """İçeriği belirtilen yeni dosya yoluna atomik biçimde UTF-8 olarak kaydeder."""
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValueError("Geçerli bir dosya yolu belirtilmelidir.")

    abs_path = os.path.abspath(file_path)
    _atomic_write_text(abs_path, content, encoding="utf-8")

    return DocumentState(
        file_path=abs_path,
        content=content,
        is_dirty=False,
        encoding="utf-8",
    )
