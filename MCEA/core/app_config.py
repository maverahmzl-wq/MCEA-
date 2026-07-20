"""
core/app_config.py
--------------------
Handles persistence of the user's last used settings, so that the next
time MCEA is launched, the form is pre-filled with the previous values.

Settings are stored as a small JSON file inside the user's home
directory (~/.mcea/settings.json). No external libraries are required.
"""

import json
from pathlib import Path
from typing import Any


class AppSettings:
    """Loads and saves the last used form values for MCEA."""

    CONFIG_DIR_NAME = ".mcea"
    CONFIG_FILE_NAME = "settings.json"

    # Sensible defaults used the very first time MCEA is launched.
    DEFAULTS: dict[str, Any] = {
        "output_dir": str(Path.home()),
        "plugin_name": "MyPlugin",
        "package_name": "com.example.myplugin",
        "main_class": "MyPlugin",
        "version": "1.0.0",
        "author": "",
        "description": "A Minecraft plugin generated with MCEA.",
        "website": "",
        "api": "Paper",
        "mc_version": "1.21",
        "java_version": "21",
        "build_system": "Gradle Kotlin DSL",
        "gen_plugin_yml": True,
        "gen_config_yml": True,
        "gen_messages_yml": True,
        "gen_permissions_yml": True,
        "gen_readme": True,
        "gen_license": True,
        "use_command_manager": True,
        "use_listener_manager": True,
        "use_config_manager": True,
        "use_file_manager": False,
        "use_message_manager": False,
        "use_vault": False,
        "use_placeholderapi": False,
        "use_luckperms": False,
        "use_adventure": False,
    }

    def __init__(self):
        self.config_dir = Path.home() / self.CONFIG_DIR_NAME
        self.config_file = self.config_dir / self.CONFIG_FILE_NAME

    def load(self) -> dict[str, Any]:
        """Load settings from disk, falling back to defaults for any
        missing or corrupted values."""
        data = dict(self.DEFAULTS)
        if self.config_file.exists():
            try:
                with self.config_file.open("r", encoding="utf-8") as handle:
                    stored = json.load(handle)
                if isinstance(stored, dict):
                    data.update(stored)
            except (json.JSONDecodeError, OSError):
                # Corrupted or unreadable settings file: ignore and use
                # defaults instead of crashing the application.
                pass
        return data

    def save(self, values: dict[str, Any]) -> None:
        """Persist the given settings dictionary to disk."""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            with self.config_file.open("w", encoding="utf-8") as handle:
                json.dump(values, handle, indent=4, ensure_ascii=False)
        except OSError:
            # Saving settings is a convenience feature; failure to save
            # should never crash the application.
            pass
