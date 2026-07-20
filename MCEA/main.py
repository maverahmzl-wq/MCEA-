"""
main.py
---------
Entry point for MCEA (Minecraft IJ IDEA).

Run with:
    python main.py

Requires Python 3.13 and customtkinter (see requirements.txt).
"""

from splash_screen import SplashScreen


def main() -> None:
    """Launch MCEA: show the splash screen, then the main window."""
    splash = SplashScreen()
    splash.run()


if __name__ == "__main__":
    main()
