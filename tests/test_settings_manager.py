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

    # TODO (Modül 4): Geçersiz tema adı ("neon") veya sınır dışı font_size içeren JSON dosyası için test ekle.


if __name__ == "__main__":
    unittest.main()
