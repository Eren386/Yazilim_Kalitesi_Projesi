"""Uygulama ayarları ve son açılan dosyalar yönetimi (Modül 1)."""

from dataclasses import asdict
import json
import os

from src.core.models import (
    DEFAULT_FONT_SIZE,
    MAX_FONT_SIZE,
    MAX_RECENT_FILES,
    MIN_FONT_SIZE,
    AppSettings,
)

VALID_THEMES = {"light", "dark"}


def clamp_font_size(size: int) -> int:
    """Yazı tipi boyutunu [MIN_FONT_SIZE, MAX_FONT_SIZE] aralığına sınırlar."""
    return max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, int(size)))


def load_settings(settings_path: str) -> AppSettings:
    """Ayarları JSON dosyasından yükler; dosya yoksa veya bozuksa varsayılanları döndürür."""
    if not os.path.isfile(settings_path):
        return AppSettings()

    try:
        with open(settings_path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, json.JSONDecodeError, ValueError):
        return AppSettings()

    if not isinstance(raw, dict):
        return AppSettings()

    theme = raw.get("theme", "light")
    if theme not in VALID_THEMES:
        theme = "light"

    raw_size = raw.get("font_size", DEFAULT_FONT_SIZE)
    try:
        font_size = clamp_font_size(int(raw_size))
    except (TypeError, ValueError):
        font_size = DEFAULT_FONT_SIZE

    font_family = raw.get("font_family", "Consolas")
    if not isinstance(font_family, str) or not font_family.strip():
        font_family = "Consolas"

    recent_raw = raw.get("recent_files", [])
    recent_files = [
        item for item in recent_raw if isinstance(item, str) and item.strip()
    ][:MAX_RECENT_FILES]

    # TODO (Modül 1): Artık diskte bulunmayan son dosyaları temizleme ve şema sürüm kontrolü eklenebilir.
    return AppSettings(
        theme=theme,
        font_family=font_family,
        font_size=font_size,
        word_wrap=bool(raw.get("word_wrap", True)),
        show_line_numbers=bool(raw.get("show_line_numbers", True)),
        recent_files=recent_files,
    )


def save_settings(settings: AppSettings, settings_path: str) -> None:
    """Uygulama ayarlarını UTF-8 JSON olarak kaydeder."""
    abs_path = os.path.abspath(settings_path)
    parent = os.path.dirname(abs_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    payload = asdict(settings)
    payload["font_size"] = clamp_font_size(settings.font_size)
    payload["recent_files"] = settings.recent_files[:MAX_RECENT_FILES]

    with open(abs_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)


def add_recent_file(settings: AppSettings, file_path: str) -> AppSettings:
    """Dosya yolunu son açılanların en başına ekler, tekrarları kaldırır ve sınırı korur."""
    normalized = os.path.abspath(file_path)
    updated = [normalized] + [p for p in settings.recent_files if os.path.abspath(p) != normalized]
    settings.recent_files = updated[:MAX_RECENT_FILES]
    return settings
