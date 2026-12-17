"""AsyaTextEditör ana uygulama penceresi (Modül 3)."""

import os
import tkinter as tk
import tkinter.font as tkfont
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
HIGHLIGHT_TAG = "search_highlight"
MAX_HIGHLIGHTED_MATCHES = 2000  # Çok büyük belgelerde arayüzün donmasını önler.
GUTTER_PADDING = 8


class AsyaTextEditorApp:
    """Ana masaüstü metin editörü penceresi."""

    def __init__(self, root: tk.Tk, settings_path: str = SETTINGS_FILENAME) -> None:
        self.root = root
        self.settings_path = settings_path
        self.settings: AppSettings = settings_manager.load_settings(self.settings_path)
        self.doc_state: DocumentState = file_manager.new_document()
        self._find_dialog: Optional[FindReplaceDialog] = None
        self._suppress_modified = False
        self._gutter_font: Optional[tkfont.Font] = None
        self._gutter_redraw_job: Optional[str] = None
        self._toolbar_buttons: list = []
        self._toolbar_separators: list = []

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

    # ------------------------------------------------------------------
    # Arayüz kurulumu
    # ------------------------------------------------------------------
    def _build_widgets(self) -> None:
        # Pack sırası: üst araç çubuğu, alt durum çubuğu, ardından kalan alanı dolduran editör.
        self._build_toolbar()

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

        self.editor_frame = tk.Frame(self.root)
        self.editor_frame.pack(fill="both", expand=True)

        self.v_scroll = tk.Scrollbar(self.editor_frame, orient="vertical")
        self.v_scroll.pack(side="right", fill="y")

        self.h_scroll = tk.Scrollbar(self.editor_frame, orient="horizontal")
        self.h_scroll.pack(side="bottom", fill="x")

        # Satır numarası paneli (gutter): metin alanından önce pack edilmeli.
        self.gutter = tk.Canvas(
            self.editor_frame, width=40, highlightthickness=0, borderwidth=0, takefocus=0
        )
        if self.settings.show_line_numbers:
            self.gutter.pack(side="left", fill="y")
        self.gutter.bind("<MouseWheel>", self._on_gutter_wheel)
        self.gutter.bind("<Button-4>", self._on_gutter_wheel)
        self.gutter.bind("<Button-5>", self._on_gutter_wheel)

        wrap_mode = tk.WORD if self.settings.word_wrap else tk.NONE
        self.text_area = tk.Text(
            self.editor_frame,
            undo=True,
            wrap=wrap_mode,
            borderwidth=0,
            padx=8,
            pady=6,
            yscrollcommand=self._on_yscroll,
            xscrollcommand=self.h_scroll.set,
        )
        self.text_area.pack(side="left", fill="both", expand=True)

        self.v_scroll.config(command=self.text_area.yview)
        self.h_scroll.config(command=self.text_area.xview)

        self.text_area.bind("<<Modified>>", self._on_text_modified)
        self.text_area.bind("<KeyRelease>", lambda _e: self._update_status_bar())
        self.text_area.bind("<ButtonRelease-1>", lambda _e: self._update_status_bar())
        self.text_area.bind("<Configure>", lambda _e: self._schedule_gutter_redraw())
        # Kelime/satır bazlı geri alma: boşluk, enter, sekme ve yapıştırma/kesme öncesi ayraç koy.
        for sep_event in (
            "<KeyPress-space>",
            "<KeyPress-Return>",
            "<KeyPress-KP_Enter>",
            "<KeyPress-Tab>",
        ):
            self.text_area.bind(sep_event, self._insert_undo_separator, add="+")
        self.text_area.bind("<<Paste>>", self._insert_undo_separator, add="+")
        self.text_area.bind("<<Cut>>", self._insert_undo_separator, add="+")

    def _build_toolbar(self) -> None:
        self.toolbar = tk.Frame(self.root, padx=6, pady=4)
        self.toolbar.pack(side="top", fill="x")

        groups = [
            [("Yeni", self.new_file), ("Aç", self.open_file_dialog), ("Kaydet", self.save_file)],
            [("Geri Al", self.undo), ("Yinele", self.redo)],
            [("Bul", lambda: self.open_find_dialog(False))],
            [("Tema Değiştir", self.toggle_theme)],
        ]
        for group_index, group in enumerate(groups):
            if group_index > 0:
                separator = tk.Frame(self.toolbar, width=1)
                separator.pack(side="left", fill="y", padx=6, pady=2)
                self._toolbar_separators.append(separator)
            for label, command in group:
                button = tk.Button(
                    self.toolbar,
                    text=label,
                    command=command,
                    relief="flat",
                    borderwidth=0,
                    padx=10,
                    pady=3,
                    cursor="hand2",
                    takefocus=0,
                    font=("Segoe UI", 9),
                )
                button.pack(side="left", padx=1)
                button.bind("<Enter>", self._on_toolbar_enter)
                button.bind("<Leave>", self._on_toolbar_leave)
                self._toolbar_buttons.append(button)

    def _on_toolbar_enter(self, event: tk.Event) -> None:
        palette = get_theme(self.settings.theme)
        event.widget.configure(bg=palette["toolbar_hover_bg"])

    def _on_toolbar_leave(self, event: tk.Event) -> None:
        palette = get_theme(self.settings.theme)
        event.widget.configure(bg=palette["toolbar_bg"])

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
        self.recent_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="Son Açılan Dosyalar", menu=self.recent_menu)
        self._refresh_recent_menu()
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
        tools_menu.add_command(
            label="Tekrar Eden Satırları Temizle",
            command=lambda: self._transform_text(text_ops.remove_duplicate_lines),
        )
        tools_menu.add_separator()
        tools_menu.add_command(
            label="Şüpheli Karakterleri Bul...", command=self.show_suspicious_chars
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
        self.line_numbers_var = tk.BooleanVar(value=self.settings.show_line_numbers)
        view_menu.add_checkbutton(
            label="Satır Numaraları",
            variable=self.line_numbers_var,
            command=self.toggle_line_numbers,
        )
        menubar.add_cascade(label="Görünüm", menu=view_menu)

        # Yardım Menüsü
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Hakkında", command=lambda: show_about_dialog(self.root))
        menubar.add_cascade(label="Yardım", menu=help_menu)

        self.root.config(menu=menubar)

    def _bind_shortcuts(self) -> None:
        shortcuts = [
            ("<Control-n>", self.new_file),
            ("<Control-o>", self.open_file_dialog),
            ("<Control-s>", self.save_file),
            ("<Control-Shift-S>", self.save_file_as),
            ("<Control-z>", self.undo),
            ("<Control-y>", self.redo),
            ("<Control-Shift-Z>", self.redo),
            ("<Control-f>", lambda: self.open_find_dialog(False)),
            ("<Control-h>", lambda: self.open_find_dialog(True)),
            ("<Control-g>", self.open_goto_line),
            ("<Control-plus>", self.zoom_in),
            ("<Control-equal>", self.zoom_in),
            ("<Control-KP_Add>", self.zoom_in),
            ("<Control-minus>", self.zoom_out),
            ("<Control-KP_Subtract>", self.zoom_out),
            ("<Control-0>", self.zoom_reset),
        ]
        for sequence, action in shortcuts:
            handler = self._make_shortcut_handler(action)
            self.root.bind(sequence, handler)
            # Metin alanına da bağlanır ve "break" döndürülür: böylece Tk'nın varsayılan
            # metin kısayolları (Ctrl+H geri silme, Ctrl+O satır ekleme) çalışmaz.
            self.text_area.bind(sequence, handler)

    @staticmethod
    def _make_shortcut_handler(action):
        def handler(_event: tk.Event) -> str:
            action()
            return "break"

        return handler

    # ------------------------------------------------------------------
    # Satır numarası paneli (gutter)
    # ------------------------------------------------------------------
    def _on_yscroll(self, first: str, last: str) -> None:
        """Metin kaydığında kaydırma çubuğunu ve satır numaralarını eşler."""
        self.v_scroll.set(first, last)
        self._schedule_gutter_redraw()

    def _on_gutter_wheel(self, event: tk.Event) -> str:
        if getattr(event, "num", None) == 4:
            step = -1
        elif getattr(event, "num", None) == 5:
            step = 1
        else:
            step = -1 if event.delta > 0 else 1
        self.text_area.yview_scroll(step * 3, "units")
        return "break"

    def _schedule_gutter_redraw(self) -> None:
        if self._gutter_redraw_job is not None:
            return
        self._gutter_redraw_job = self.root.after_idle(self._redraw_gutter)

    def _redraw_gutter(self) -> None:
        self._gutter_redraw_job = None
        if not self.settings.show_line_numbers or self._gutter_font is None:
            return

        palette = get_theme(self.settings.theme)
        total_lines = int(self.text_area.index("end-1c").split(".")[0])
        digits = max(3, len(str(total_lines)))
        width = self._gutter_font.measure("9" * digits) + 2 * GUTTER_PADDING
        if int(float(self.gutter.cget("width"))) != width:
            self.gutter.configure(width=width)

        self.gutter.delete("all")
        ascent = self._gutter_font.metrics("ascent")
        index = self.text_area.index("@0,0")
        while True:
            info = self.text_area.dlineinfo(index)
            if info is None:
                break
            line_str, col_str = index.split(".")
            if int(line_str) > total_lines:
                break
            # Sözcük kaydırmada devam eden görüntü satırlarına numara yazılmaz.
            if col_str == "0":
                _x, y, _w, _h, baseline = info
                self.gutter.create_text(
                    width - GUTTER_PADDING,
                    y + baseline - ascent,
                    anchor="ne",
                    text=line_str,
                    font=self._gutter_font,
                    fill=palette["gutter_fg"],
                )
            next_index = self.text_area.index(f"{index}+1display lines")
            if self.text_area.compare(next_index, "<=", index):
                break
            index = next_index

    def toggle_line_numbers(self) -> None:
        self.settings.show_line_numbers = bool(self.line_numbers_var.get())
        if self.settings.show_line_numbers:
            self.gutter.pack(side="left", fill="y", before=self.text_area)
            self._schedule_gutter_redraw()
        else:
            self.gutter.pack_forget()
        settings_manager.save_settings(self.settings, self.settings_path)

    # ------------------------------------------------------------------
    # Editör yardımcıları
    # ------------------------------------------------------------------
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

    def _insert_undo_separator(self, _event: Optional[tk.Event] = None) -> None:
        """Geri alma yığınına ayraç ekler; tuş/olay akışını kesmemek için None döndürür."""
        self.text_area.edit_separator()

    def _sync_dirty_state(self) -> None:
        """Metin alanını son kaydedilen/açılan içerikle karşılaştırarak dirty durumunu günceller."""
        is_dirty = self._get_editor_text() != self.doc_state.content
        if is_dirty != self.doc_state.is_dirty:
            self.doc_state.is_dirty = is_dirty
            self._update_title()

    def _on_text_modified(self, _event: tk.Event) -> None:
        if self._suppress_modified:
            self.text_area.edit_modified(False)
            return
        if self.text_area.edit_modified():
            self._sync_dirty_state()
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
        line_str = cursor_pos.split(".")[0]
        col_num = len(self.text_area.get(f"{line_str}.0", tk.INSERT)) + 1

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
        # Metin her değiştiğinde (veya imleç/ekran güncellendiğinde) satır numaralarını da tazele.
        self._schedule_gutter_redraw()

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

    # ------------------------------------------------------------------
    # Dosya işlemleri
    # ------------------------------------------------------------------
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
        self._open_path(file_path)

    def open_recent_file(self, file_path: str) -> None:
        """`Son Açılan Dosyalar` alt menüsünden seçilen dosyayı açar."""
        if not self._confirm_discard_or_save():
            return
        self._open_path(file_path)

    def _open_path(self, file_path: str) -> bool:
        try:
            loaded = file_manager.open_file(file_path)
        except (FileNotFoundError, FileTooLargeError, FileEncodingError, OSError) as exc:
            messagebox.showerror("Dosya Açılamadı", str(exc), parent=self.root)
            if not os.path.exists(file_path):
                self._forget_recent_file(file_path)
            return False

        self.doc_state = loaded
        self._set_editor_text(loaded.content)
        settings_manager.add_recent_file(self.settings, file_path)
        settings_manager.save_settings(self.settings, self.settings_path)
        self._refresh_recent_menu()
        self._update_title()
        self._update_status_bar()
        return True

    def _forget_recent_file(self, file_path: str) -> None:
        """Diskte artık bulunmayan dosyayı son açılanlar listesinden çıkarır."""
        if file_path in self.settings.recent_files:
            self.settings.recent_files.remove(file_path)
            settings_manager.save_settings(self.settings, self.settings_path)
        self._refresh_recent_menu()

    @staticmethod
    def _shorten_path(path: str, max_len: int = 60) -> str:
        if len(path) <= max_len:
            return path
        return "…" + path[-(max_len - 1):]

    def _refresh_recent_menu(self) -> None:
        self.recent_menu.delete(0, "end")
        recent = list(self.settings.recent_files)
        if not recent:
            self.recent_menu.add_command(label="(Boş)", state="disabled")
            return
        for number, path in enumerate(recent, start=1):
            self.recent_menu.add_command(
                label=f"{number}. {self._shorten_path(path)}",
                underline=0,
                command=lambda p=path: self.open_recent_file(p),
            )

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
        self._refresh_recent_menu()
        self._update_title()
        self._update_status_bar()
        return True

    def undo(self) -> None:
        try:
            self.text_area.edit_undo()
        except tk.TclError:
            pass
        self._suppress_modified = True
        try:
            self.text_area.edit_modified(False)
        finally:
            self._suppress_modified = False
        self._sync_dirty_state()
        self._update_status_bar()
        self.text_area.focus_set()

    def redo(self) -> None:
        try:
            self.text_area.edit_redo()
        except tk.TclError:
            pass
        self._suppress_modified = True
        try:
            self.text_area.edit_modified(False)
        finally:
            self._suppress_modified = False
        self._sync_dirty_state()
        self._update_status_bar()
        self.text_area.focus_set()

    def _replace_editor_content(self, updated: str) -> None:
        """Tüm metni değiştirir; işlem tek adımda geri alınabilir (Ctrl+Z)."""
        cursor = self.text_area.index(tk.INSERT)
        self._suppress_modified = True
        self.text_area.configure(autoseparators=False)
        try:
            self.text_area.edit_separator()
            self.text_area.delete("1.0", tk.END)
            if updated:
                self.text_area.insert("1.0", updated)
            self.text_area.edit_separator()
            self.text_area.edit_modified(False)
        finally:
            self.text_area.configure(autoseparators=True)
            self._suppress_modified = False
        self.text_area.mark_set(tk.INSERT, cursor)
        self._sync_dirty_state()

    def _transform_text(self, transform_fn) -> None:
        current = self._get_editor_text()
        updated = transform_fn(current)
        if updated != current:
            self._replace_editor_content(updated)
            self._update_title()
            self._update_status_bar()

    # ------------------------------------------------------------------
    # Arama ve vurgulama
    # ------------------------------------------------------------------
    # Konumlar "satır.0 + N karakter" biçiminde verilir ve uzunluklar get() ile ölçülür.
    # Tk 8.6, emoji gibi U+FFFF üstü karakterleri bazı indekslerde 1, bazılarında 2 sayar;
    # bu yöntem her iki durumda ve Tk 9'da da Python karakter sayımıyla aynı sonucu verir.
    @staticmethod
    def _match_span(line: int, column: int, length: int) -> tuple[str, str]:
        """1-tabanlı (satır, sütun) konumundaki eşleşmenin Tk başlangıç/bitiş indeksleri."""
        start_idx = f"{line}.0+{column - 1}c"
        return start_idx, f"{start_idx}+{length}c"

    def _char_offset(self, tk_index: str) -> int:
        """Tk indeksini metin başından itibaren Python karakter konumuna çevirir."""
        return len(self.text_area.get("1.0", tk_index))

    def _cursor_char_offset(self) -> int:
        return self._char_offset(tk.INSERT)

    def _select_match(self, match: SearchMatch) -> None:
        start_idx, end_idx = self._match_span(match.line, match.column, match.end - match.start)
        self.text_area.tag_remove("sel", "1.0", tk.END)
        self.text_area.tag_add("sel", start_idx, end_idx)
        self.text_area.mark_set(tk.INSERT, end_idx)
        self.text_area.see(start_idx)
        self.text_area.focus_set()

    def _clear_highlights(self) -> None:
        self.text_area.tag_remove(HIGHLIGHT_TAG, "1.0", tk.END)

    def _highlight_matches(self, query: str, case_sensitive: bool, whole_word: bool) -> int:
        """Tüm eşleşmeleri `highlight_bg` ile vurgular; toplam eşleşme sayısını döndürür."""
        self._clear_highlights()
        if not query:
            return 0
        content = self._get_editor_text()
        matches = search_replace.find_all(content, query, case_sensitive, whole_word)
        for match in matches[:MAX_HIGHLIGHTED_MATCHES]:
            start_idx, end_idx = self._match_span(
                match.line, match.column, match.end - match.start
            )
            self.text_area.tag_add(HIGHLIGHT_TAG, start_idx, end_idx)
        return len(matches)

    def show_suspicious_chars(self) -> None:
        """Görünmez, yön değiştiren veya Latin harfi taklit eden karakterleri vurgular."""
        content = self._get_editor_text()
        findings = text_ops.find_suspicious_chars(content)
        self._clear_highlights()
        if not findings:
            messagebox.showinfo(
                "Şüpheli Karakterler", "Şüpheli karakter bulunamadı.", parent=self.root
            )
            return

        for item in findings[:MAX_HIGHLIGHTED_MATCHES]:
            start_idx, end_idx = self._match_span(item.line, item.column, 1)
            self.text_area.tag_add(HIGHLIGHT_TAG, start_idx, end_idx)
        first = findings[0]
        self._select_match(
            SearchMatch(start=first.index, end=first.index + 1, line=first.line, column=first.column)
        )

        shown = 15
        lines = [
            f"Satır {f.line}, Sütun {f.column}: {f.code} {f.name} ({f.kind})"
            for f in findings[:shown]
        ]
        if len(findings) > shown:
            lines.append(f"... ve {len(findings) - shown} karakter daha")
        messagebox.showwarning(
            "Şüpheli Karakterler",
            f"{len(findings)} şüpheli karakter bulundu ve vurgulandı:\n\n" + "\n".join(lines),
            parent=self.root,
        )

    def open_find_dialog(self, show_replace: bool) -> None:
        if self._find_dialog is not None and self._find_dialog.winfo_exists():
            self._find_dialog.destroy()
        self._find_dialog = FindReplaceDialog(
            self.root,
            on_find_next=self._find_next_action,
            on_find_prev=self._find_prev_action,
            on_replace_one=self._replace_one_action,
            on_replace_all=self._replace_all_action,
            on_count_matches=lambda q, cs, ww: search_replace.count_matches(
                self._get_editor_text(), q, cs, ww
            ),
            on_query_changed=self._highlight_matches,
            show_replace=show_replace,
        )
        self._find_dialog.bind("<Destroy>", self._on_find_dialog_destroy, add="+")

    def _on_find_dialog_destroy(self, event: tk.Event) -> None:
        # Vurgular yalnızca arama penceresi açıkken geçerlidir (geçici vurgu).
        if event.widget is self._find_dialog:
            try:
                self._clear_highlights()
            except tk.TclError:
                pass

    def _find_next_action(self, query: str, case_sensitive: bool, whole_word: bool) -> bool:
        self._highlight_matches(query, case_sensitive, whole_word)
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
        self._highlight_matches(query, case_sensitive, whole_word)
        content = self._get_editor_text()
        offset = self._cursor_char_offset()
        # İmleç seçili eşleşmenin sonundadır; "Önceki" o eşleşmeyi tekrar seçmemeli.
        try:
            sel_start = self.text_area.index("sel.first")
            offset = min(offset, self._char_offset(sel_start))
        except tk.TclError:
            pass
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
            offset = self._char_offset(sel_start)
        except tk.TclError:
            pass

        match = search_replace.find_next(
            content, query, start_index=offset, case_sensitive=case_sensitive, whole_word=whole_word
        )
        if match is None:
            return False

        updated = search_replace.replace_one(content, match, replacement)
        self._replace_editor_content(updated)
        # İmleç değiştirilen metnin sonuna konur; sonraki "Değiştir" bir sonraki eşleşmeye geçer.
        _start, end_idx = self._match_span(match.line, match.column, len(replacement))
        self.text_area.tag_remove("sel", "1.0", tk.END)
        self.text_area.mark_set(tk.INSERT, end_idx)
        self.text_area.see(end_idx)
        self._highlight_matches(query, case_sensitive, whole_word)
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
            self._replace_editor_content(updated)
            self._highlight_matches(query, case_sensitive, whole_word)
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

    # ------------------------------------------------------------------
    # Tema, yazı tipi ve görünüm
    # ------------------------------------------------------------------
    def set_theme(self, theme_name: str) -> None:
        self.settings.theme = theme_name
        settings_manager.save_settings(self.settings, self.settings_path)
        self._apply_theme()

    def toggle_theme(self) -> None:
        """Araç çubuğundaki `Tema Değiştir` düğmesi: açık <-> karanlık."""
        self.set_theme("dark" if self.settings.theme == "light" else "light")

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
        # Arama vurgusu; seçili eşleşme (sel) vurgunun üstünde görünsün.
        self.text_area.tag_configure(
            HIGHLIGHT_TAG, background=palette["highlight_bg"], foreground=palette["highlight_fg"]
        )
        self.text_area.tag_raise("sel")
        self.gutter.configure(bg=palette["gutter_bg"])
        self.status_bar.configure(bg=palette["status_bg"], fg=palette["status_fg"])

        self.toolbar.configure(bg=palette["toolbar_bg"])
        for button in self._toolbar_buttons:
            button.configure(
                bg=palette["toolbar_bg"],
                fg=palette["toolbar_fg"],
                activebackground=palette["toolbar_hover_bg"],
                activeforeground=palette["toolbar_fg"],
            )
        for separator in self._toolbar_separators:
            separator.configure(bg=palette["toolbar_sep"])

        self._schedule_gutter_redraw()

    def _apply_font(self) -> None:
        self.settings.font_size = settings_manager.clamp_font_size(self.settings.font_size)
        self.text_area.configure(font=(self.settings.font_family, self.settings.font_size))
        if self._gutter_font is None:
            self._gutter_font = tkfont.Font(
                root=self.root, family=self.settings.font_family, size=self.settings.font_size
            )
        else:
            self._gutter_font.configure(
                family=self.settings.font_family, size=self.settings.font_size
            )
        self._schedule_gutter_redraw()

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
        self._schedule_gutter_redraw()

    def on_exit(self) -> None:
        if not self._confirm_discard_or_save():
            return
        settings_manager.save_settings(self.settings, self.settings_path)
        if self._gutter_redraw_job is not None:
            try:
                self.root.after_cancel(self._gutter_redraw_job)
            except tk.TclError:
                pass
            self._gutter_redraw_job = None
        self.root.destroy()
