"""AsyaTextEditör ana uygulama penceresi (Modül 3)."""

import os
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional

from src import APP_NAME
from src.core import file_manager, search_replace, settings_manager, text_ops
from src.core.models import (
    DEFAULT_FONT_SIZE,
    AppSettings,
    DocumentState,
    FileEncodingError,
    FileTooLargeError,
    SearchMatch,
)
from src.ui.dialogs import FindReplaceDialog, GoToLineDialog, show_about_dialog
from src.ui.themes import get_theme

SETTINGS_FILENAME = "settings.json"


class AsyaTextEditorApp:
    """Ana masaüstü metin editörü penceresi."""

    def __init__(self, root: tk.Tk, settings_path: str = SETTINGS_FILENAME) -> None:
        self.root = root
        self.settings_path = settings_path
        self.settings: AppSettings = settings_manager.load_settings(self.settings_path)
        self.doc_state: DocumentState = file_manager.new_document()
        self._find_dialog: Optional[FindReplaceDialog] = None
        self._suppress_modified = False

        self.root.geometry("960x640")
        self.root.minsize(640, 420)
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

        self._build_widgets()
        self._build_menus()
        self._bind_shortcuts()
        self._apply_theme()
        self._apply_font()
        self._update_title()
        self._update_status_bar()

    def _build_widgets(self) -> None:
        self.editor_frame = tk.Frame(self.root)
        self.editor_frame.pack(fill="both", expand=True)

        self.v_scroll = tk.Scrollbar(self.editor_frame, orient="vertical")
        self.v_scroll.pack(side="right", fill="y")

        self.h_scroll = tk.Scrollbar(self.editor_frame, orient="horizontal")
        self.h_scroll.pack(side="bottom", fill="x")

        # TODO (Modül 3): Sol tarafa senkronize satır numarası paneli (gutter) ve üst araç çubuğu eklenebilir.
        wrap_mode = tk.WORD if self.settings.word_wrap else tk.NONE
        self.text_area = tk.Text(
            self.editor_frame,
            undo=True,
            wrap=wrap_mode,
            borderwidth=0,
            padx=8,
            pady=6,
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
        )
        self.text_area.pack(side="left", fill="both", expand=True)

        self.v_scroll.config(command=self.text_area.yview)
        self.h_scroll.config(command=self.text_area.xview)

        self.status_var = tk.StringVar(value="")
        self.status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            padx=10,
            pady=4,
            font=("Segoe UI", 9),
        )
        self.status_bar.pack(side="bottom", fill="x")

        self.text_area.bind("<<Modified>>", self._on_text_modified)
        self.text_area.bind("<KeyRelease>", lambda _e: self._update_status_bar())
        self.text_area.bind("<ButtonRelease-1>", lambda _e: self._update_status_bar())

    def _build_menus(self) -> None:
        menubar = tk.Menu(self.root)

        # Dosya Menüsü
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Yeni", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Aç...", accelerator="Ctrl+O", command=self.open_file_dialog)
        file_menu.add_command(label="Kaydet", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(
            label="Farklı Kaydet...", accelerator="Ctrl+Shift+S", command=self.save_file_as
        )
        # TODO (Modül 3): Son Açılan Dosyalar (Recent Files) alt menüsü buraya bağlanabilir.
        file_menu.add_separator()
        file_menu.add_command(label="Çıkış", command=self.on_exit)
        menubar.add_cascade(label="Dosya", menu=file_menu)

        # Düzenle Menüsü
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Geri Al", accelerator="Ctrl+Z", command=self.undo)
        edit_menu.add_command(label="Yinele", accelerator="Ctrl+Y", command=self.redo)
        edit_menu.add_separator()
        edit_menu.add_command(
            label="Bul...", accelerator="Ctrl+F", command=lambda: self.open_find_dialog(False)
        )
        edit_menu.add_command(
            label="Bul ve Değiştir...",
            accelerator="Ctrl+H",
            command=lambda: self.open_find_dialog(True),
        )
        edit_menu.add_command(label="Satıra Git...", accelerator="Ctrl+G", command=self.open_goto_line)
        menubar.add_cascade(label="Düzenle", menu=edit_menu)

        # Metin Araçları Menüsü
        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(
            label="BÜYÜK HARF", command=lambda: self._transform_text(text_ops.to_uppercase)
        )
        tools_menu.add_command(
            label="küçük harf", command=lambda: self._transform_text(text_ops.to_lowercase)
        )
        tools_menu.add_command(
            label="Başlık Harf", command=lambda: self._transform_text(text_ops.to_titlecase)
        )
        tools_menu.add_separator()
        tools_menu.add_command(
            label="Satırları Sırala (A-Z)",
            command=lambda: self._transform_text(text_ops.sort_lines),
        )
        tools_menu.add_command(
            label="Boş Satırları Temizle",
            command=lambda: self._transform_text(text_ops.remove_empty_lines),
        )
        tools_menu.add_command(
            label="Satır Sonu Boşlukları Temizle",
            command=lambda: self._transform_text(text_ops.trim_trailing_whitespace),
        )
        menubar.add_cascade(label="Metin Araçları", menu=tools_menu)

        # Görünüm Menüsü
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Açık Tema", command=lambda: self.set_theme("light"))
        view_menu.add_command(label="Karanlık Tema", command=lambda: self.set_theme("dark"))
        view_menu.add_separator()
        view_menu.add_command(label="Yazı Tipini Büyüt", accelerator="Ctrl++", command=self.zoom_in)
        view_menu.add_command(label="Yazı Tipini Küçült", accelerator="Ctrl+-", command=self.zoom_out)
        view_menu.add_command(label="Yazı Boyutunu Sıfırla", accelerator="Ctrl+0", command=self.zoom_reset)
        view_menu.add_separator()
        self.word_wrap_var = tk.BooleanVar(value=self.settings.word_wrap)
        view_menu.add_checkbutton(
            label="Sözcük Kaydırma", variable=self.word_wrap_var, command=self.toggle_word_wrap
        )
        menubar.add_cascade(label="Görünüm", menu=view_menu)

        # Yardım Menüsü
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Hakkında", command=lambda: show_about_dialog(self.root))
        menubar.add_cascade(label="Yardım", menu=help_menu)

        self.root.config(menu=menubar)

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-n>", lambda _e: self.new_file())
        self.root.bind("<Control-o>", lambda _e: self.open_file_dialog())
        self.root.bind("<Control-s>", lambda _e: self.save_file())
        self.root.bind("<Control-Shift-S>", lambda _e: self.save_file_as())
        self.root.bind("<Control-f>", lambda _e: self.open_find_dialog(False))
        self.root.bind("<Control-h>", lambda _e: self.open_find_dialog(True))
        self.root.bind("<Control-g>", lambda _e: self.open_goto_line())
        self.root.bind("<Control-plus>", lambda _e: self.zoom_in())
        self.root.bind("<Control-equal>", lambda _e: self.zoom_in())
        self.root.bind("<Control-minus>", lambda _e: self.zoom_out())
        self.root.bind("<Control-0>", lambda _e: self.zoom_reset())

    def _get_editor_text(self) -> str:
        # tk.Text sonuna otomatik tek '\n' eklediği için end-1c ile okunur.
        return self.text_area.get("1.0", "end-1c")

    def _set_editor_text(self, content: str) -> None:
        self._suppress_modified = True
        try:
            self.text_area.delete("1.0", tk.END)
            if content:
                self.text_area.insert("1.0", content)
            self.text_area.edit_modified(False)
            self.text_area.edit_reset()
        finally:
            self._suppress_modified = False

    def _on_text_modified(self, _event: tk.Event) -> None:
        if self._suppress_modified:
            self.text_area.edit_modified(False)
            return
        if self.text_area.edit_modified():
            if not self.doc_state.is_dirty:
                self.doc_state.is_dirty = True
                self._update_title()
            self.text_area.edit_modified(False)
            self._update_status_bar()

    def _update_title(self) -> None:
        name = (
            os.path.basename(self.doc_state.file_path)
            if self.doc_state.file_path
            else "Adsız"
        )
        dirty_marker = "*" if self.doc_state.is_dirty else ""
        self.root.title(f"{APP_NAME} - {name}{dirty_marker}")

    def _update_status_bar(self) -> None:
        cursor_pos = self.text_area.index(tk.INSERT)
        line_str, col_str = cursor_pos.split(".")
        col_num = int(col_str) + 1

        content = self._get_editor_text()
        stats = text_ops.compute_stats(content)
        save_label = "Kaydedilmedi" if self.doc_state.is_dirty else "Kaydedildi"
        self.status_var.set(
            f"Satır {line_str}, Sütun {col_num}  |  "
            f"Kelime: {stats.word_count}  |  "
            f"Karakter: {stats.char_count}  |  "
            f"Okuma: ~{stats.reading_time_seconds} sn  |  "
            f"{save_label}"
        )

    def _confirm_discard_or_save(self) -> bool:
        """Kaydedilmemiş değişiklik varsa kullanıcıya sorar; işleme devam edilmeli mi döndürür."""
        if not self.doc_state.is_dirty:
            return True
        answer = messagebox.askyesnocancel(
            "Kaydedilmemiş Değişiklikler",
            "Belgede kaydedilmemiş değişiklikler var. Kaydetmek ister misiniz?",
            parent=self.root,
        )
        if answer is None:
            return False
        if answer is True:
            return self.save_file()
        return True

    def new_file(self) -> None:
        if not self._confirm_discard_or_save():
            return
        self.doc_state = file_manager.new_document()
        self._set_editor_text("")
        self._update_title()
        self._update_status_bar()

    def open_file_dialog(self) -> None:
        if not self._confirm_discard_or_save():
            return
        file_path = filedialog.askopenfilename(
            parent=self.root,
            title="Dosya Aç",
            filetypes=[("Metin Dosyaları", "*.txt *.md *.py *.log"), ("Tüm Dosyalar", "*.*")],
        )
        if not file_path:
            return

        try:
            loaded = file_manager.open_file(file_path)
        except (FileNotFoundError, FileTooLargeError, FileEncodingError, OSError) as exc:
            messagebox.showerror("Dosya Açılamadı", str(exc), parent=self.root)
            return

        self.doc_state = loaded
        self._set_editor_text(loaded.content)
        settings_manager.add_recent_file(self.settings, file_path)
        settings_manager.save_settings(self.settings, self.settings_path)
        self._update_title()
        self._update_status_bar()

    def save_file(self) -> bool:
        content = self._get_editor_text()
        if not self.doc_state.file_path:
            return self.save_file_as()
        try:
            self.doc_state = file_manager.save_file(self.doc_state, content)
        except OSError as exc:
            messagebox.showerror("Kaydetme Hatası", str(exc), parent=self.root)
            return False
        self._update_title()
        self._update_status_bar()
        return True

    def save_file_as(self) -> bool:
        file_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Farklı Kaydet",
            defaultextension=".txt",
            filetypes=[("Metin Dosyaları", "*.txt"), ("Markdown", "*.md"), ("Tüm Dosyalar", "*.*")],
        )
        if not file_path:
            return False
        content = self._get_editor_text()
        try:
            self.doc_state = file_manager.save_file_as(file_path, content)
        except OSError as exc:
            messagebox.showerror("Kaydetme Hatası", str(exc), parent=self.root)
            return False
        settings_manager.add_recent_file(self.settings, file_path)
        settings_manager.save_settings(self.settings, self.settings_path)
        self._update_title()
        self._update_status_bar()
        return True

    def undo(self) -> None:
        try:
            self.text_area.edit_undo()
        except tk.TclError:
            pass

    def redo(self) -> None:
        try:
            self.text_area.edit_redo()
        except tk.TclError:
            pass

    def _transform_text(self, transform_fn) -> None:
        current = self._get_editor_text()
        updated = transform_fn(current)
        if updated != current:
            self._suppress_modified = True
            try:
                self.text_area.delete("1.0", tk.END)
                if updated:
                    self.text_area.insert("1.0", updated)
                self.text_area.edit_modified(False)
            finally:
                self._suppress_modified = False
            self.doc_state.is_dirty = True
            self._update_title()
            self._update_status_bar()

    def _cursor_char_offset(self) -> int:
        content = self._get_editor_text()
        line_str, col_str = self.text_area.index(tk.INSERT).split(".")
        target_line = int(line_str)
        target_col = int(col_str)
        lines = content.split("\n")
        offset = sum(len(lines[i]) + 1 for i in range(min(target_line - 1, len(lines))))
        return offset + target_col

    def _select_match(self, match: SearchMatch) -> None:
        start_idx = f"{match.line}.{match.column - 1}"
        end_idx = f"{start_idx}+{match.end - match.start}c"
        self.text_area.tag_remove("sel", "1.0", tk.END)
        self.text_area.tag_add("sel", start_idx, end_idx)
        self.text_area.mark_set(tk.INSERT, end_idx)
        self.text_area.see(start_idx)
        self.text_area.focus_set()

    def open_find_dialog(self, show_replace: bool) -> None:
        if self._find_dialog is not None and self._find_dialog.winfo_exists():
            self._find_dialog.destroy()
        self._find_dialog = FindReplaceDialog(
            self.root,
            on_find_next=self._find_next_action,
            on_find_prev=self._find_prev_action,
            on_replace_one=self._replace_one_action,
            on_replace_all=self._replace_all_action,
            on_count_matches=lambda q, cs, ww: len(
                search_replace.find_all(self._get_editor_text(), q, cs, ww)
            ),
            show_replace=show_replace,
        )

    def _find_next_action(self, query: str, case_sensitive: bool, whole_word: bool) -> bool:
        content = self._get_editor_text()
        offset = self._cursor_char_offset()
        match = search_replace.find_next(
            content, query, start_index=offset, case_sensitive=case_sensitive, whole_word=whole_word
        )
        if match is None:
            return False
        self._select_match(match)
        return True

    def _find_prev_action(self, query: str, case_sensitive: bool, whole_word: bool) -> bool:
        content = self._get_editor_text()
        offset = self._cursor_char_offset()
        match = search_replace.find_previous(
            content, query, start_index=offset, case_sensitive=case_sensitive, whole_word=whole_word
        )
        if match is None:
            return False
        self._select_match(match)
        return True

    def _replace_one_action(
        self, query: str, replacement: str, case_sensitive: bool, whole_word: bool
    ) -> bool:
        content = self._get_editor_text()
        offset = self._cursor_char_offset()
        # Seçili bir eşleşme varsa başlangıcından itibaren ara
        try:
            sel_start = self.text_area.index("sel.first")
            line_s, col_s = sel_start.split(".")
            lines = content.split("\n")
            offset = sum(len(lines[i]) + 1 for i in range(int(line_s) - 1)) + int(col_s)
        except tk.TclError:
            pass

        match = search_replace.find_next(
            content, query, start_index=offset, case_sensitive=case_sensitive, whole_word=whole_word
        )
        if match is None:
            return False

        updated = search_replace.replace_one(content, match, replacement)
        self._suppress_modified = True
        try:
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert("1.0", updated)
            self.text_area.edit_modified(False)
        finally:
            self._suppress_modified = False
        self.doc_state.is_dirty = True
        self._update_title()
        self._update_status_bar()
        return True

    def _replace_all_action(
        self, query: str, replacement: str, case_sensitive: bool, whole_word: bool
    ) -> int:
        content = self._get_editor_text()
        updated, count = search_replace.replace_all(
            content, query, replacement, case_sensitive=case_sensitive, whole_word=whole_word
        )
        if count > 0:
            self._suppress_modified = True
            try:
                self.text_area.delete("1.0", tk.END)
                self.text_area.insert("1.0", updated)
                self.text_area.edit_modified(False)
            finally:
                self._suppress_modified = False
            self.doc_state.is_dirty = True
            self._update_title()
            self._update_status_bar()
        return count

    def open_goto_line(self) -> None:
        content = self._get_editor_text()
        max_line = max(1, content.count("\n") + 1)
        GoToLineDialog(self.root, max_line=max_line, on_go_to_line=self._go_to_line_action)

    def _go_to_line_action(self, line_number: int) -> None:
        content = self._get_editor_text()
        valid_line = text_ops.validate_line_number(content, line_number)
        index = f"{valid_line}.0"
        self.text_area.mark_set(tk.INSERT, index)
        self.text_area.see(index)
        self.text_area.focus_set()
        self._update_status_bar()

    def set_theme(self, theme_name: str) -> None:
        self.settings.theme = theme_name
        settings_manager.save_settings(self.settings, self.settings_path)
        self._apply_theme()

    def _apply_theme(self) -> None:
        palette = get_theme(self.settings.theme)
        self.root.configure(bg=palette["bg"])
        self.editor_frame.configure(bg=palette["bg"])
        self.text_area.configure(
            bg=palette["editor_bg"],
            fg=palette["editor_fg"],
            insertbackground=palette["cursor"],
            selectbackground=palette["select_bg"],
            selectforeground=palette["select_fg"],
        )
        self.status_bar.configure(bg=palette["status_bg"], fg=palette["status_fg"])

    def _apply_font(self) -> None:
        self.settings.font_size = settings_manager.clamp_font_size(self.settings.font_size)
        self.text_area.configure(font=(self.settings.font_family, self.settings.font_size))

    def zoom_in(self) -> None:
        self.settings.font_size = settings_manager.clamp_font_size(self.settings.font_size + 2)
        self._apply_font()
        settings_manager.save_settings(self.settings, self.settings_path)

    def zoom_out(self) -> None:
        self.settings.font_size = settings_manager.clamp_font_size(self.settings.font_size - 2)
        self._apply_font()
        settings_manager.save_settings(self.settings, self.settings_path)

    def zoom_reset(self) -> None:
        self.settings.font_size = DEFAULT_FONT_SIZE
        self._apply_font()
        settings_manager.save_settings(self.settings, self.settings_path)

    def toggle_word_wrap(self) -> None:
        self.settings.word_wrap = bool(self.word_wrap_var.get())
        self.text_area.configure(wrap=tk.WORD if self.settings.word_wrap else tk.NONE)
        settings_manager.save_settings(self.settings, self.settings_path)

    def on_exit(self) -> None:
        if not self._confirm_discard_or_save():
            return
        settings_manager.save_settings(self.settings, self.settings_path)
        self.root.destroy()
