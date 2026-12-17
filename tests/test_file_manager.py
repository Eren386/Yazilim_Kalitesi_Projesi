"""Dosya yönetimi birim testleri (Modül 4)."""

import os
import tempfile
import unittest
from dataclasses import replace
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

    # ------------------------------------------------------------------
    # Sınır Değer Analizi (BVA) — FR-02: 0 bayt <= boyut <= 10 MB
    # ------------------------------------------------------------------
    def _write_temp(self, data: bytes) -> str:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(data)
            path = tmp.name
        self.addCleanup(os.remove, path)
        return path

    def test_open_zero_byte_file_is_allowed(self) -> None:
        path = self._write_temp(b"")
        doc = file_manager.open_file(path)
        self.assertEqual(doc.content, "")
        self.assertFalse(doc.is_dirty)

    def test_open_exact_max_size_is_allowed(self) -> None:
        path = self._write_temp(b"sinir")
        with patch("os.path.getsize", return_value=MAX_FILE_SIZE_BYTES):
            doc = file_manager.open_file(path)
        self.assertEqual(doc.content, "sinir")

    def test_open_just_below_max_size_is_allowed(self) -> None:
        path = self._write_temp(b"sinir")
        with patch("os.path.getsize", return_value=MAX_FILE_SIZE_BYTES - 1):
            self.assertEqual(file_manager.open_file(path).content, "sinir")

    def test_validate_file_size_returns_size(self) -> None:
        path = self._write_temp("çğış".encode("utf-8"))
        self.assertEqual(file_manager.validate_file_size(path), 8)

    # ------------------------------------------------------------------
    # Denklik Sınıfları (EP) — FR-02 / FR-03 / NFR-03
    # ------------------------------------------------------------------
    def test_open_utf8_bom_file_strips_bom_and_keeps_encoding(self) -> None:
        path = self._write_temp(b"\xef\xbb\xbfBOM'lu \xc3\xa7ay")
        doc = file_manager.open_file(path)
        self.assertEqual(doc.content, "BOM'lu çay")
        self.assertEqual(doc.encoding, "utf-8-sig")

        file_manager.save_file(doc, "yeni içerik")
        with open(path, "rb") as handle:
            self.assertTrue(handle.read().startswith(b"\xef\xbb\xbf"))

    def test_open_normalizes_crlf_and_cr_line_endings(self) -> None:
        path = self._write_temp("bir\r\niki\rüç".encode("utf-8"))
        self.assertEqual(file_manager.open_file(path).content, "bir\niki\nüç")

    def test_open_binary_file_with_null_byte_raises(self) -> None:
        path = self._write_temp(b"PNG\x00\x01\x02")
        with self.assertRaises(FileEncodingError):
            file_manager.open_file(path)

    def test_open_directory_raises_file_not_found(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(FileNotFoundError):
                file_manager.open_file(tmpdir)

    def test_save_file_as_rejects_empty_path(self) -> None:
        for bad_path in ("", "   "):
            with self.assertRaises(ValueError):
                file_manager.save_file_as(bad_path, "metin")

    def test_save_writes_lf_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "satirlar.txt")
            file_manager.save_file_as(path, "a\nb\n")
            with open(path, "rb") as handle:
                self.assertEqual(handle.read(), b"a\nb\n")

    def test_save_file_as_creates_missing_parent_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "alt", "klasor", "not.txt")
            file_manager.save_file_as(path, "içerik")
            self.assertEqual(file_manager.open_file(path).content, "içerik")

    # ------------------------------------------------------------------
    # Hata toleransı — NFR-05: yarıda kalan yazma eski dosyayı bozmamalı
    # ------------------------------------------------------------------
    def test_failed_save_keeps_original_file_and_leaves_no_temp(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "korunan.txt")
            doc = file_manager.save_file_as(path, "orijinal")
            with patch("os.replace", side_effect=OSError("disk dolu")):
                with self.assertRaises(OSError):
                    file_manager.save_file(doc, "yarim kalan yazma")
            self.assertEqual(file_manager.open_file(path).content, "orijinal")
            self.assertEqual(os.listdir(tmpdir), ["korunan.txt"])

    # ------------------------------------------------------------------
    # Durum Geçişi — FR-01 / FR-04 / FR-05: temiz -> kirli -> kaydet -> temiz
    # ------------------------------------------------------------------
    def test_document_state_transitions(self) -> None:
        doc = file_manager.new_document()
        self.assertFalse(doc.is_dirty)  # Yeni belge: temiz

        doc = replace(doc, content="taslak", is_dirty=True)
        self.assertTrue(doc.is_dirty)  # Düzenleme: kirli
        with self.assertRaises(ValueError):  # Adsız belge doğrudan kaydedilemez
            file_manager.save_file(doc, doc.content)

        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "durum.txt")
            doc = file_manager.save_file_as(path, doc.content)
            self.assertFalse(doc.is_dirty)  # Farklı Kaydet: temiz
            self.assertEqual(doc.file_path, os.path.abspath(path))

            doc = replace(doc, content="taslak 2", is_dirty=True)
            doc = file_manager.save_file(doc, doc.content)
            self.assertFalse(doc.is_dirty)  # Kaydet: tekrar temiz
            self.assertEqual(file_manager.open_file(path).content, "taslak 2")


if __name__ == "__main__":
    unittest.main()
