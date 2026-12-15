"""Bul-Değiştir, Satıra Git ve Hakkında pencereleri (Modül 3)."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from src import APP_NAME, __version__
from src.core.models import InvalidLineNumberError


class FindReplaceDialog(tk.Toplevel):
    """Bul ve Değiştir iletişim penceresi."""

    def __init__(
        self,
        master: tk.Misc,
        on_find_next: Callable[[str, bool, bool], bool],
        on_find_prev: Callable[[str, bool, bool], bool],
        on_replace_one: Callable[[str, str, bool, bool], bool],
        on_replace_all: Callable[[str, str, bool, bool], int],
        on_count_matches: Optional[Callable[[str, bool, bool], int]] = None,
        show_replace: bool = True,
        on_query_changed: Optional[Callable[[str, bool, bool], int]] = None,
    ) -> None:
        super().__init__(master)
        self.title("Bul ve Değiştir" if show_replace else "Bul")
        self.resizable(False, False)
        self.transient(master)

        self._on_find_next = on_find_next
        self._on_find_prev = on_find_prev
        self._on_replace_one = on_replace_one
        self._on_replace_all = on_replace_all
        self._on_count_matches = on_count_matches
        # Yazı yazılırken / seçenekler değişirken çağrılır; toplam eşleşme sayısını döndürür.
        self._on_query_changed = on_query_changed

        self.find_var = tk.StringVar()
        self.replace_var = tk.StringVar()
        self.case_var = tk.BooleanVar(value=False)
        self.whole_word_var = tk.BooleanVar(value=False)
        self.info_var = tk.StringVar(value="")

        self._build_ui(show_replace)
        self.find_entry.focus_set()
        self.bind("<Escape>", lambda _e: self.destroy())

        self.find_var.trace_add("write", self._handle_query_changed)
        self.case_var.trace_add("write", self._handle_query_changed)
        self.whole_word_var.trace_add("write", self._handle_query_changed)

    def _build_ui(self, show_replace: bool) -> None:
        frame = ttk.Frame(self, padding=12)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Aranan:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.find_entry = ttk.Entry(frame, textvariable=self.find_var, width=32)
        self.find_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=4)
        self.find_entry.bind("<Return>", lambda _e: self._handle_find_next())

        if show_replace:
            ttk.Label(frame, text="Yeni Metin:").grid(
                row=1, column=0, sticky="w", padx=(0, 8), pady=4
            )
            self.replace_entry = ttk.Entry(frame, textvariable=self.replace_var, width=32)
            self.replace_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=4)

        options_frame = ttk.Frame(frame)
        options_frame.grid(row=2, column=0, columnspan=3, sticky="w", pady=(6, 4))
        ttk.Checkbutton(
            options_frame, text="Büyük/Küçük Harf Duyarlı", variable=self.case_var
        ).pack(side="left", padx=(0, 12))
        ttk.Checkbutton(
            options_frame, text="Tam Sözcük", variable=self.whole_word_var
        ).pack(side="left")

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(8, 4))
        ttk.Button(btn_frame, text="Sonraki", command=self._handle_find_next).pack(
            side="left", padx=(0, 4)
        )
        ttk.Button(btn_frame, text="Önceki", command=self._handle_find_prev).pack(
            side="left", padx=(0, 4)
        )
        if show_replace:
            ttk.Button(btn_frame, text="Değiştir", command=self._handle_replace_one).pack(
                side="left", padx=(0, 4)
            )
            ttk.Button(btn_frame, text="Tümünü Değiştir", command=self._handle_replace_all).pack(
                side="left"
            )

        # Eşleşme sayacı: canlı arama sırasında ve Sonraki/Önceki sonrasında güncellenir.
        ttk.Label(frame, textvariable=self.info_var).grid(
            row=4, column=0, columnspan=3, sticky="w", pady=(4, 0)
        )

    def _handle_query_changed(self, *_args: str) -> None:
        """Canlı vurgulama: aranan metin veya seçenekler değişince tüm eşleşmeleri günceller."""
        if self._on_query_changed is None:
            return
        query = self.find_var.get()
        total = self._on_query_changed(query, self.case_var.get(), self.whole_word_var.get())
        if not query:
            self.info_var.set("")
        elif total == 0:
            self.info_var.set("Eşleşme bulunamadı.")
        else:
            self.info_var.set(f"Toplam eşleşme: {total}")

    def _update_match_info(self, found: bool) -> None:
        query = self.find_var.get()
        if not query:
            self.info_var.set("Aranacak metni girin.")
            return
        if not found:
            self.info_var.set("Eşleşme bulunamadı.")
            return
        if self._on_count_matches is not None:
            total = self._on_count_matches(query, self.case_var.get(), self.whole_word_var.get())
            self.info_var.set(f"Toplam eşleşme: {total}")
        else:
            self.info_var.set("Eşleşme seçildi.")

    def _handle_find_next(self) -> None:
        found = self._on_find_next(
            self.find_var.get(), self.case_var.get(), self.whole_word_var.get()
        )
        self._update_match_info(found)

    def _handle_find_prev(self) -> None:
        found = self._on_find_prev(
            self.find_var.get(), self.case_var.get(), self.whole_word_var.get()
        )
        self._update_match_info(found)

    def _handle_replace_one(self) -> None:
        replaced = self._on_replace_one(
            self.find_var.get(),
            self.replace_var.get(),
            self.case_var.get(),
            self.whole_word_var.get(),
        )
        self.info_var.set("1 eşleşme değiştirildi." if replaced else "Değiştirilecek eşleşme yok.")

    def _handle_replace_all(self) -> None:
        count = self._on_replace_all(
            self.find_var.get(),
            self.replace_var.get(),
            self.case_var.get(),
            self.whole_word_var.get(),
        )
        self.info_var.set(f"Toplam {count} eşleşme değiştirildi.")


class GoToLineDialog(tk.Toplevel):
    """Belirtilen satır numarasına odaklanma iletişim penceresi."""

    def __init__(
        self,
        master: tk.Misc,
        max_line: int,
        on_go_to_line: Callable[[int], None],
    ) -> None:
        super().__init__(master)
        self.title("Satıra Git")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        self._on_go_to_line = on_go_to_line
        self.line_var = tk.StringVar(value="1")

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text=f"Satır Numarası (1 - {max_line}):").pack(anchor="w")
        entry = ttk.Entry(frame, textvariable=self.line_var, width=24)
        entry.pack(fill="x", pady=(6, 10))
        entry.select_range(0, tk.END)
        entry.focus_set()
        entry.bind("<Return>", lambda _e: self._submit())

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="Git", command=self._submit).pack(side="right")
        ttk.Button(btn_frame, text="İptal", command=self.destroy).pack(
            side="right", padx=(0, 6)
        )

    def _submit(self) -> None:
        raw = self.line_var.get().strip()
        try:
            line_num = int(raw)
            self._on_go_to_line(line_num)
            self.destroy()
        except InvalidLineNumberError as exc:
            messagebox.showwarning("Geçersiz Satır", str(exc), parent=self)
        except ValueError:
            messagebox.showwarning(
                "Geçersiz Giriş", "Lütfen geçerli bir tam sayı girin.", parent=self
            )


def show_about_dialog(master: tk.Misc) -> None:
    """Uygulama ve Grup 10 hakkında bilgi penceresini gösterir."""
    messagebox.showinfo(
        f"{APP_NAME} Hakkında",
        (
            f"{APP_NAME} v{__version__}\n\n"
            "Yazılım Kalitesi ve Sınaması Dersi Proje Çalışması\n"
            "Grup 10:\n"
            "- Abdullah Eren Korkmaz\n"
            "- Samet Astarcı\n"
            "- Yusuf İslam Çelik\n"
            "- Ahmet Şahin Yılmaz\n\n"
            "Python & Tkinter ile geliştirilmiştir."
        ),
        parent=master,
    )
