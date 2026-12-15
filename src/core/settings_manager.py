"""Uygulama ayarları ve son açılan dosyalar yönetimi (Modül 1)."""

from dataclasses import asdict
import json
import os
import tempfile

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


def prune_missing_recent_files(recent_files: list[str]) -> list[str]:
    """Diskte artık bulunmayan veya yinelenen son dosya yollarını temizler."""
    cleaned: list[str] = []
    seen: set[str] = set()

    for item in recent_files:
        if not isinstance(item, str) or not item.strip():
            continue
        abs_path = os.path.abspath(item)
        key = os.path.normcase(abs_path)
        if key in seen:
            continue
        if os.path.isfile(abs_path):
            seen.add(key)
            cleaned.append(abs_path)
            if len(cleaned) >= MAX_RECENT_FILES:
                break

    return cleaned


def _deduplicate_recent_files(recent_files: list[str]) -> list[str]:
    """Varlık kontrolü yapmadan yinelenen son dosya yollarını temizleyip sınırlar."""
    deduped: list[str] = []
    seen: set[str] = set()

    for item in recent_files:
        if not isinstance(item, str) or not item.strip():
            continue
        abs_path = os.path.abspath(item)
        key = os.path.normcase(abs_path)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(abs_path)
        if len(deduped) >= MAX_RECENT_FILES:
            break

    return deduped


def load_settings(settings_path: str) -> AppSettings:
    """Ayarları JSON dosyasından yükler; dosya yoksa veya bozuksa varsayılanları döndürür."""
    if not os.path.isfile(settings_path):
        return AppSettings()

    try:
        with open(settings_path, "r", encoding="utf-8-sig") as handle:
            raw = json.load(handle)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return AppSettings()

    if not isinstance(raw, dict):
        return AppSettings()

    theme = raw.get("theme", "light")
    if theme not in VALID_THEMES:
        theme = "light"

    raw_size = raw.get("font_size", DEFAULT_FONT_SIZE)
    if isinstance(raw_size, bool):
        font_size = DEFAULT_FONT_SIZE
    else:
        try:
            font_size = clamp_font_size(int(raw_size))
        except (TypeError, ValueError):
            font_size = DEFAULT_FONT_SIZE

    font_family_raw = raw.get("font_family", "Consolas")
    if isinstance(font_family_raw, str) and font_family_raw.strip():
        font_family = font_family_raw.strip()
    else:
        font_family = "Consolas"

    word_wrap_raw = raw.get("word_wrap", True)
    word_wrap = word_wrap_raw if isinstance(word_wrap_raw, bool) else True

    show_line_numbers_raw = raw.get("show_line_numbers", True)
    show_line_numbers = (
        show_line_numbers_raw if isinstance(show_line_numbers_raw, bool) else True
    )

    recent_raw = raw.get("recent_files", [])
    recent_files = (
        prune_missing_recent_files(recent_raw) if isinstance(recent_raw, list) else []
    )

    return AppSettings(
        theme=theme,
        font_family=font_family,
        font_size=font_size,
        word_wrap=word_wrap,
        show_line_numbers=show_line_numbers,
        recent_files=recent_files,
    )


def save_settings(settings: AppSettings, settings_path: str) -> None:
    """Uygulama ayarlarını atomik biçimde UTF-8 JSON olarak kaydeder."""
    abs_path = os.path.abspath(settings_path)
    parent = os.path.dirname(abs_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    payload = asdict(settings)
    payload["theme"] = settings.theme if settings.theme in VALID_THEMES else "light"
    payload["font_size"] = clamp_font_size(settings.font_size)
    payload["font_family"] = (
        settings.font_family.strip()
        if isinstance(settings.font_family, str) and settings.font_family.strip()
        else "Consolas"
    )
    payload["recent_files"] = _deduplicate_recent_files(settings.recent_files)

    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=parent or ".",
            prefix=".asyatext_settings_",
            suffix=".tmp",
            delete=False,
        ) as tmp_handle:
            tmp_path = tmp_handle.name
            json.dump(payload, tmp_handle, ensure_ascii=False, indent=2)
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


def add_recent_file(settings: AppSettings, file_path: str) -> AppSettings:
    """Dosya yolunu son açılanların en başına ekler, tekrarları kaldırır ve sınırı korur."""
    if not isinstance(file_path, str) or not file_path.strip():
        return settings

    normalized = os.path.abspath(file_path)
    normalized_key = os.path.normcase(normalized)
    updated = [normalized] + [
        p
        for p in settings.recent_files
        if isinstance(p, str)
        and p.strip()
        and os.path.normcase(os.path.abspath(p)) != normalized_key
    ]
    settings.recent_files = updated[:MAX_RECENT_FILES]
    return settings
