"""Ayarlar ve son dosyalar yönetimi birim testleri (Modül 4)."""

import os
import tempfile
import unittest

from src.core import settings_manager
from src.core.models import (
    DEFAULT_FONT_SIZE,
    MAX_FONT_SIZE,
    MAX_RECENT_FILES,
    MIN_FONT_SIZE,
    AppSettings,
)


class TestSettingsManager(unittest.TestCase):
    def test_load_missing_returns_defaults(self) -> None:
        settings = settings_manager.load_settings("olmayan_ayar_dosyasi.json")
        self.assertEqual(settings.theme, "light")
        self.assertEqual(settings.font_size, DEFAULT_FONT_SIZE)
        self.assertTrue(settings.word_wrap)

    def test_load_corrupt_json_returns_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "settings.json")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("{bozuk json")
            settings = settings_manager.load_settings(path)
            self.assertEqual(settings.theme, "light")
            self.assertEqual(settings.font_size, DEFAULT_FONT_SIZE)

    def test_save_and_load_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "settings.json")
            original = AppSettings(theme="dark", font_size=18, word_wrap=False)
            settings_manager.save_settings(original, path)
            loaded = settings_manager.load_settings(path)
            self.assertEqual(loaded.theme, "dark")
            self.assertEqual(loaded.font_size, 18)
            self.assertFalse(loaded.word_wrap)

    def test_clamp_font_size_boundaries(self) -> None:
        self.assertEqual(settings_manager.clamp_font_size(MIN_FONT_SIZE - 1), MIN_FONT_SIZE)
        self.assertEqual(settings_manager.clamp_font_size(MIN_FONT_SIZE), MIN_FONT_SIZE)
        self.assertEqual(settings_manager.clamp_font_size(MAX_FONT_SIZE), MAX_FONT_SIZE)
        self.assertEqual(settings_manager.clamp_font_size(MAX_FONT_SIZE + 1), MAX_FONT_SIZE)

    def test_add_recent_file_deduplicates_and_limits(self) -> None:
        settings = AppSettings()
        for idx in range(MAX_RECENT_FILES + 2):
            settings_manager.add_recent_file(settings, f"dosya_{idx}.txt")

        self.assertEqual(len(settings.recent_files), MAX_RECENT_FILES)
        self.assertTrue(settings.recent_files[0].endswith(f"dosya_{MAX_RECENT_FILES + 1}.txt"))

        # Var olan bir dosyayı tekrar ekleyince en başa taşınmalı, liste uzamamalı
        settings_manager.add_recent_file(settings, "dosya_2.txt")
        self.assertEqual(len(settings.recent_files), MAX_RECENT_FILES)
        self.assertTrue(settings.recent_files[0].endswith("dosya_2.txt"))

    # ------------------------------------------------------------------
    # Geçersiz / sınır dışı JSON değerleri — FR-17 / FR-18 / FR-20
    # ------------------------------------------------------------------
    def _load_from_json(self, content: str) -> AppSettings:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "settings.json")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            return settings_manager.load_settings(path)

    def test_invalid_theme_falls_back_to_light(self) -> None:
        settings = self._load_from_json('{"theme": "neon", "font_size": 14}')
        self.assertEqual(settings.theme, "light")
        self.assertEqual(settings.font_size, 14)

    def test_out_of_range_font_size_is_clamped(self) -> None:
        self.assertEqual(self._load_from_json('{"font_size": 100}').font_size, MAX_FONT_SIZE)
        self.assertEqual(self._load_from_json('{"font_size": 2}').font_size, MIN_FONT_SIZE)
        self.assertEqual(self._load_from_json('{"font_size": -5}').font_size, MIN_FONT_SIZE)

    def test_non_numeric_font_size_uses_default(self) -> None:
        for raw in ('"büyük"', "null", "true", "[12]"):
            with self.subTest(font_size=raw):
                settings = self._load_from_json(f'{{"font_size": {raw}}}')
                self.assertEqual(settings.font_size, DEFAULT_FONT_SIZE)

    def test_wrong_types_use_defaults(self) -> None:
        settings = self._load_from_json(
            '{"word_wrap": "evet", "show_line_numbers": 0, "font_family": "", "recent_files": "x"}'
        )
        self.assertTrue(settings.word_wrap)
        self.assertTrue(settings.show_line_numbers)
        self.assertEqual(settings.font_family, "Consolas")
        self.assertEqual(settings.recent_files, [])

    def test_json_root_not_object_uses_defaults(self) -> None:
        settings = self._load_from_json('["dark", 20]')
        self.assertEqual(settings.theme, "light")
        self.assertEqual(settings.font_size, DEFAULT_FONT_SIZE)

    def test_settings_with_utf8_bom_are_read(self) -> None:
        settings = self._load_from_json('﻿{"theme": "dark"}')
        self.assertEqual(settings.theme, "dark")

    # ------------------------------------------------------------------
    # Sınır Değer Analizi (BVA) — FR-18: [8, 48] pt
    # ------------------------------------------------------------------
    def test_clamp_font_size_inner_boundaries(self) -> None:
        self.assertEqual(settings_manager.clamp_font_size(MIN_FONT_SIZE + 1), MIN_FONT_SIZE + 1)
        self.assertEqual(settings_manager.clamp_font_size(MAX_FONT_SIZE - 1), MAX_FONT_SIZE - 1)
        self.assertEqual(settings_manager.clamp_font_size(DEFAULT_FONT_SIZE), DEFAULT_FONT_SIZE)

    def test_save_settings_sanitizes_invalid_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "settings.json")
            settings_manager.save_settings(AppSettings(theme="neon", font_size=99), path)
            loaded = settings_manager.load_settings(path)
            self.assertEqual(loaded.theme, "light")
            self.assertEqual(loaded.font_size, MAX_FONT_SIZE)

    # ------------------------------------------------------------------
    # Son Açılan Dosyalar — FR-06
    # ------------------------------------------------------------------
    def test_missing_recent_files_are_pruned_on_load(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            existing = os.path.join(tmpdir, "var.txt")
            with open(existing, "w", encoding="utf-8") as handle:
                handle.write("x")
            missing = os.path.join(tmpdir, "silinmis.txt")
            path = os.path.join(tmpdir, "settings.json")
            settings_manager.save_settings(
                AppSettings(recent_files=[missing, existing, existing]), path
            )
            loaded = settings_manager.load_settings(path)
            self.assertEqual(loaded.recent_files, [os.path.abspath(existing)])

    def test_add_recent_file_ignores_empty_path(self) -> None:
        settings = AppSettings(recent_files=["a.txt"])
        settings_manager.add_recent_file(settings, "   ")
        self.assertEqual(settings.recent_files, ["a.txt"])

    def test_recent_files_exact_limit(self) -> None:
        settings = AppSettings()
        for idx in range(MAX_RECENT_FILES):
            settings_manager.add_recent_file(settings, f"dosya_{idx}.txt")
        self.assertEqual(len(settings.recent_files), MAX_RECENT_FILES)
        self.assertTrue(settings.recent_files[-1].endswith("dosya_0.txt"))


if __name__ == "__main__":
    unittest.main()
