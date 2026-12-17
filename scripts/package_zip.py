"""Grup10 AsyaTextEditor.zip teslim paketini oluşturma ve doğrulama aracı."""

import argparse
import os
import sys
import zipfile

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_ZIP_NAME = "Grup10 AsyaTextEditor.zip"

REQUIRED_PATHS = [
    "main.py",
    "README.md",
    "src/__init__.py",
    "src/core/models.py",
    "src/core/file_manager.py",
    "src/core/settings_manager.py",
    "src/core/search_replace.py",
    "src/core/text_ops.py",
    "src/ui/main_window.py",
    "docs/GEREKSINIMLER.md",
    "docs/KURULUM.md",
    "docs/KULLANIM.md",
]

EXCLUDED_DIRS = {"__pycache__", "venv", "env"}
EXCLUDED_EXTENSIONS = {".pyc", ".pyo", ".pdf", ".zip"}
EXCLUDED_FILES = {"settings.json"}


def check_required_files() -> list[str]:
    """Eksik olan zorunlu teslim dosyalarının listesini döndürür."""
    missing = []
    for rel_path in REQUIRED_PATHS:
        full_path = os.path.join(ROOT_DIR, rel_path)
        if not os.path.exists(full_path):
            missing.append(rel_path)
    return missing


def create_submission_zip(output_path: str) -> int:
    """Teslim ZIP dosyasını oluşturur ve eklenen dosya sayısını döndürür."""
    count = 0
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
            # Gizli klasörler (.git, .vscode, .idea vb.) pakete alınmaz.
            dirnames[:] = [
                d for d in sorted(dirnames) if d not in EXCLUDED_DIRS and not d.startswith(".")
            ]
            for filename in sorted(filenames):
                if filename in EXCLUDED_FILES or filename.startswith("."):
                    continue
                _, ext = os.path.splitext(filename)
                if ext.lower() in EXCLUDED_EXTENSIONS:
                    continue
                full_path = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(full_path, ROOT_DIR)
                zf.write(full_path, arcname=os.path.join("Grup10 AsyaTextEditor", rel_path))
                count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Grup 10 teslim ZIP paketi aracı")
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="ZIP oluşturmadan yalnızca zorunlu dosyaların varlığını kontrol eder.",
    )
    parser.add_argument(
        "--output",
        default=os.path.join(ROOT_DIR, DEFAULT_ZIP_NAME),
        help="Oluşturulacak ZIP dosyasının yolu.",
    )
    args = parser.parse_args()

    missing = check_required_files()
    if missing:
        print("Eksik zorunlu dosyalar:", file=sys.stderr)
        for item in missing:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print("Zorunlu teslim dosyaları eksiksiz.")
    if args.check_only:
        return 0

    added = create_submission_zip(args.output)
    print(f"ZIP oluşturuldu: {args.output} ({added} dosya eklendi)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
