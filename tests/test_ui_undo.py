"""Arayüz Geri Al / Yinele ve kayıt durumu senkronizasyonu testleri."""

import os
import tempfile
import tkinter as tk
import unittest

from src.core import file_manager
from src.ui.main_window import AsyaTextEditorApp


class TestUiUndoRedo(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self._settings_path = os.path.join(self._tmpdir.name, "settings.json")
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self._tmpdir.cleanup()
            raise unittest.SkipTest(f"Tk ekranı başlatılamadı: {exc}") from exc
        self.root.withdraw()
        self.app = AsyaTextEditorApp(self.root, settings_path=self._settings_path)
        self.root.update_idletasks()

    def tearDown(self) -> None:
        try:
            self.root.destroy()
        finally:
            self._tmpdir.cleanup()

    def test_undo_separator_bindings_registered(self) -> None:
        for seq in (
            "<KeyPress-space>",
            "<KeyPress-Return>",
            "<KeyPress-KP_Enter>",
            "<KeyPress-Tab>",
            "<<Paste>>",
            "<<Cut>>",
        ):
            self.assertTrue(self.app.text_area.bind(seq), f"Eksik bağlama: {seq}")

        for seq in ("<Control-z>", "<Control-y>", "<Control-Shift-Z>"):
            self.assertTrue(self.root.bind(seq), f"Eksik root kısayolu: {seq}")
            self.assertTrue(self.app.text_area.bind(seq), f"Eksik editör kısayolu: {seq}")

    def test_word_and_line_boundary_undo_redo(self) -> None:
        # Boşluk ve satır sonu öncesi ayraç eklendiğinde her sözcük/satır ayrı geri alınmalı.
        self.app.text_area.insert("end-1c", "kelime1")
        self.app._insert_undo_separator()
        self.app.text_area.insert("end-1c", " ")
        self.app.text_area.insert("end-1c", "kelime2")
        self.app._insert_undo_separator()
        self.app.text_area.insert("end-1c", "\n")
        self.app.text_area.insert("end-1c", "satir2")
        self.root.update()

        self.assertEqual(self.app._get_editor_text(), "kelime1 kelime2\nsatir2")

        self.app.undo()
        self.assertEqual(self.app._get_editor_text(), "kelime1 kelime2")

        self.app.undo()
        self.assertEqual(self.app._get_editor_text(), "kelime1")

        self.app.undo()
        self.assertEqual(self.app._get_editor_text(), "")
        self.assertFalse(self.app.doc_state.is_dirty)

        self.app.redo()
        self.assertEqual(self.app._get_editor_text(), "kelime1")
        self.assertTrue(self.app.doc_state.is_dirty)

        self.app.redo()
        self.assertEqual(self.app._get_editor_text(), "kelime1 kelime2")

        self.app.redo()
        self.assertEqual(self.app._get_editor_text(), "kelime1 kelime2\nsatir2")

    def test_undo_back_to_saved_content_clears_dirty_flag(self) -> None:
        file_path = os.path.join(self._tmpdir.name, "not.txt")
        file_manager.save_file_as(file_path, "baslangic")
        self.assertTrue(self.app._open_path(file_path))
        self.assertFalse(self.app.doc_state.is_dirty)

        self.app.text_area.insert("end-1c", " ekleme")
        self.root.update()
        self.assertTrue(self.app.doc_state.is_dirty)
        self.assertTrue(self.root.title().endswith("*"))
        self.assertIn("Kaydedilmedi", self.app.status_var.get())

        self.app.undo()
        self.root.update()
        self.assertEqual(self.app._get_editor_text(), "baslangic")
        self.assertFalse(self.app.doc_state.is_dirty)
        self.assertFalse(self.root.title().endswith("*"))
        self.assertIn("Kaydedildi", self.app.status_var.get())

        self.app.redo()
        self.root.update()
        self.assertEqual(self.app._get_editor_text(), "baslangic ekleme")
        self.assertTrue(self.app.doc_state.is_dirty)
        self.assertTrue(self.root.title().endswith("*"))

    def test_undo_after_saving_change_marks_dirty_again(self) -> None:
        file_path = os.path.join(self._tmpdir.name, "kayit.txt")
        self.app.doc_state = file_manager.save_file_as(file_path, "ilk")
        self.app._set_editor_text("ilk")
        self.app.text_area.insert("end-1c", " iki")
        self.root.update()
        self.assertTrue(self.app.save_file())
        self.assertFalse(self.app.doc_state.is_dirty)

        self.app.undo()
        self.root.update()
        self.assertEqual(self.app._get_editor_text(), "ilk")
        self.assertTrue(self.app.doc_state.is_dirty)
        self.assertIn("Kaydedilmedi", self.app.status_var.get())

    def test_transform_and_replace_all_undo_redo_single_step(self) -> None:
        self.app.text_area.insert("1.0", "elma armut elma")
        self.root.update()

        self.app._transform_text(lambda s: s.upper())
        self.assertEqual(self.app._get_editor_text(), "ELMA ARMUT ELMA")
        self.assertTrue(self.app.doc_state.is_dirty)

        self.app.undo()
        self.assertEqual(self.app._get_editor_text(), "elma armut elma")

        self.app.redo()
        self.assertEqual(self.app._get_editor_text(), "ELMA ARMUT ELMA")

        count = self.app._replace_all_action("ELMA", "NAR", True, True)
        self.assertEqual(count, 2)
        self.assertEqual(self.app._get_editor_text(), "NAR ARMUT NAR")

        self.app.undo()
        self.assertEqual(self.app._get_editor_text(), "ELMA ARMUT ELMA")


if __name__ == "__main__":
    unittest.main()
