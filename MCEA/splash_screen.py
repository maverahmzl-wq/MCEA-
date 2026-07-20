"""
splash_screen.py
-------------------
Splash screen shown at MCEA startup. Displays the application name,
subtitle and a progress bar that fills while templates are loaded.
Once loading reaches 100%, the main window is opened.
"""

import customtkinter as ctk

from templates.template_loader import TemplateLoader
from ui.main_window import MainWindow


class SplashScreen:
    """Simple, fast splash screen with a filling progress bar."""

    WINDOW_WIDTH = 420
    WINDOW_HEIGHT = 230

    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("MCEA")
        self.root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.root.resizable(False, False)
        self._center_window()

        self.loader = TemplateLoader()
        self._build_widgets()

    def _center_window(self) -> None:
        self.root.update_idletasks()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - self.WINDOW_WIDTH) // 2
        y = (screen_h - self.WINDOW_HEIGHT) // 2
        self.root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

    def _build_widgets(self) -> None:
        title_label = ctk.CTkLabel(
            self.root, text="MCEA", font=ctk.CTkFont(size=30, weight="bold")
        )
        title_label.pack(pady=(32, 4))

        subtitle_label = ctk.CTkLabel(
            self.root,
            text="Minecraft Creator for Easy Addons",
            font=ctk.CTkFont(size=13),
        )
        subtitle_label.pack(pady=(0, 24))

        self.status_label = ctk.CTkLabel(
            self.root, text="Loading...", font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=(0, 10))

        self.progress_bar = ctk.CTkProgressBar(self.root, width=300, corner_radius=0)
        self.progress_bar.pack(pady=(0, 8))
        self.progress_bar.set(0)

        self.percent_label = ctk.CTkLabel(self.root, text="0%")
        self.percent_label.pack()

    def run(self) -> None:
        """Start the splash loading sequence, then hand off to the main
        window once loading completes."""
        self.root.after(150, self._load_step)
        self.root.mainloop()

    def _load_step(self) -> None:
        progress, label, done = self.loader.step()
        self.progress_bar.set(progress)
        self.percent_label.configure(text=f"{int(progress * 100)}%")
        self.status_label.configure(text=label)

        if done:
            self.root.after(250, self._finish)
        else:
            self.root.after(120, self._load_step)

    def _finish(self) -> None:
        self.root.destroy()
        app = MainWindow()
        app.mainloop()
