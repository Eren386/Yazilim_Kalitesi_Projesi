"""Açık ve karanlık tema renk paletleri (Modül 3)."""

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#F3F4F6",
        "fg": "#111827",
        "editor_bg": "#FFFFFF",
        "editor_fg": "#111827",
        "gutter_bg": "#E5E7EB",
        "gutter_fg": "#4B5563",
        "status_bg": "#E5E7EB",
        "status_fg": "#1F2937",
        "select_bg": "#BFDBFE",
        "select_fg": "#111827",
        "highlight_bg": "#FEF08A",
        "cursor": "#111827",
    },
    "dark": {
        "bg": "#1E1E2E",
        "fg": "#CDD6F4",
        "editor_bg": "#181825",
        "editor_fg": "#CDD6F4",
        "gutter_bg": "#11111B",
        "gutter_fg": "#7F849C",
        "status_bg": "#11111B",
        "status_fg": "#BAC2DE",
        "select_bg": "#45475A",
        "select_fg": "#CDD6F4",
        "highlight_bg": "#89B4FA",
        "cursor": "#F5E0DC",
    },
}


def get_theme(theme_name: str) -> dict[str, str]:
    """Geçerli tema sözlüğünü döndürür; bilinmeyen adlarda 'light' kullanır."""
    return THEMES.get(theme_name, THEMES["light"])
