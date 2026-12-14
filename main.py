"""AsyaTextEditör başlangıç noktası."""

import tkinter as tk

from src.ui.main_window import AsyaTextEditorApp


def main() -> None:
    root = tk.Tk()
    AsyaTextEditorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
