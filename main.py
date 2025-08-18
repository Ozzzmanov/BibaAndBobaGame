# -*- coding: utf-8 -*-
import tkinter as tk
import sys
from src.ui.main_window import MainWindow
from src.config.settings import Settings

def main():
    """Основная функция для запуска приложения."""
    settings = Settings()
    root = tk.Tk()

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    # Масштабирование вкл
    settings.scale_ui_for_resolution(screen_height)

    root.title(settings.get("window.title"))

    root.geometry(settings.get("window.geometry"))

    root.resizable(
        settings.get("window.resizable_w", True),
        settings.get("window.resizable_h", True)
    )
    root.configure(bg=settings.get("ui.main_background_color"))
    root.attributes('-fullscreen', settings.get("window.fullscreen", True))

    app = MainWindow(root, settings)
    root.mainloop()

if __name__ == "__main__":
    main()