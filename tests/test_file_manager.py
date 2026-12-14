"""Dosya yönetimi birim testleri (Modül 4)."""

import os
import tempfile
import unittest
from unittest.mock import patch

from src.core import file_manager
from src.core.models import (
    MAX_FILE_SIZE_BYTES,
    FileEncodingError,
    FileTooLargeError,
)


class TestFileManager(unittest.TestCase):
    def test_new_document_defaults(self) -> None:
        doc = file_manager.new_document()
        self.assertIsNone(doc.file_path)
        self.assertEqual(doc.content, "")
        self.assertFalse(doc.is_dirty)
        self.assertEqual(doc.encoding, "utf-8")

    def test_save_and_open_turkish_utf8_roundtrip(self) -> None:
        turkish_text = "Merhaba dünya!\nTürkçe karakterler: çğıöşü ÇĞIÖŞÜ"
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "ornek.txt")
            saved = file_manager.save_file_as(path, turkish_text)
            self.assertFalse(saved.is_dirty)
            self.assertEqual(saved.content, turkish_text)

            opened = file_manager.open_file(path)
            self.assertEqual(opened.content, turkish_text)
            self.assertFalse(opened.is_dirty)

            updated = file_manager.save_file(opened, "Güncellendi")
            self.assertEqual(updated.content, "Güncellendi")
            self.assertFalse(updated.is_dirty)

    def test_save_file_without_path_raises(self) -> None:
        doc = file_manager.new_document()
        with self.assertRaises(ValueError):
            file_manager.save_file(doc, "deneme")

    def test_open_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            file_manager.open_file("olmayan_dosya_12345.txt")

    def test_open_too_large_file_raises(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        try:
            with patch("os.path.getsize", return_value=MAX_FILE_SIZE_BYTES + 1):
                with self.assertRaises(FileTooLargeError):
                    file_manager.open_file(tmp_path)
        finally:
            os.remove(tmp_path)

    def test_open_invalid_utf8_raises(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"\xff\xfe\xfd\x80")
            tmp_path = tmp.name
        try:
            with self.assertRaises(FileEncodingError):
                file_manager.open_file(tmp_path)
        finally:
            os.remove(tmp_path)

    # TODO (Modül 4): Sınır değer testi ekle (MAX_FILE_SIZE_BYTES tam eşitken izin verilmeli, 0 bayt boş dosya açılabilmeli).


if __name__ == "__main__":
    unittest.main()
