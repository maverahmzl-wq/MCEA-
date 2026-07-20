"""
ui/main_window.py
--------------------
The main MCEA window. Built to look and feel like an old-school IDE
setup wizard: a plain window, a real menu bar, labelled entries,
comboboxes and checkboxes grouped into clearly bordered sections, and
a row of buttons at the bottom. No animations, no rounded "glass"
styling.
"""

import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.app_config import AppSettings
from core.config_model import ProjectConfig
from core.project_generator import ProjectGenerator, ProjectGeneratorError
from core import validators


# Flat, old-school widget defaults: square corners, no rounding.
CORNER_RADIUS = 0
BORDER_WIDTH = 1

MC_VERSIONS = [
    "1.21.4", "1.21.3", "1.21.1", "1.21",
    "1.20.6", "1.20.4", "1.20.1",
    "1.19.4", "1.19.2",
]
JAVA_VERSIONS = ["21", "17", "11"]
API_OPTIONS = ["Paper", "Purpur", "Spigot"]
BUILD_SYSTEM_OPTIONS = ["Gradle Kotlin DSL", "Maven"]


class MainWindow(ctk.CTk):
    """The main MCEA application window."""

    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 650

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("MCEA - Minecraft Creator for Easy Addons")
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.minsize(900, 600)
        self.resizable(True, True)

        self.settings = AppSettings()
        self._last_generated_project: Path | None = None

        # Tk variables backing every form field.
        self._init_variables()

        self._build_menu()
        self._build_layout()
        self._load_settings_into_form()

    # ------------------------------------------------------------------
    # Variable setup
    # ------------------------------------------------------------------

    def _init_variables(self) -> None:
        """Create every Tk variable used by the form."""
        self.var_output_dir = tk.StringVar()
        self.var_plugin_name = tk.StringVar()
        self.var_package_name = tk.StringVar()
        self.var_main_class = tk.StringVar()
        self.var_version = tk.StringVar()
        self.var_author = tk.StringVar()
        self.var_description = tk.StringVar()
        self.var_website = tk.StringVar()

        self.var_api = tk.StringVar()
        self.var_mc_version = tk.StringVar()
        self.var_java_version = tk.StringVar()
        self.var_build_system = tk.StringVar()

        self.var_gen_plugin_yml = tk.BooleanVar()
        self.var_gen_config_yml = tk.BooleanVar()
        self.var_gen_messages_yml = tk.BooleanVar()
        self.var_gen_permissions_yml = tk.BooleanVar()
        self.var_gen_readme = tk.BooleanVar()
        self.var_gen_license = tk.BooleanVar()

        self.var_use_command_manager = tk.BooleanVar()
        self.var_use_listener_manager = tk.BooleanVar()
        self.var_use_config_manager = tk.BooleanVar()
        self.var_use_file_manager = tk.BooleanVar()
        self.var_use_message_manager = tk.BooleanVar()

        self.var_use_vault = tk.BooleanVar()
        self.var_use_placeholderapi = tk.BooleanVar()
        self.var_use_luckperms = tk.BooleanVar()
        self.var_use_adventure = tk.BooleanVar()

    # ------------------------------------------------------------------
    # Menu bar
    # ------------------------------------------------------------------

    def _build_menu(self) -> None:
        """Build the classic top menu bar (File / Edit / Help)."""
        menu_bar = tk.Menu(self)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Generate Project", command=self._on_generate)
        file_menu.add_command(label="Open Project Folder", command=self._on_open_folder)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_exit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(label="Reset Form", command=self._on_reset)
        menu_bar.add_cascade(label="Edit", menu=edit_menu)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="About MCEA", command=self._show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)

        self.configure(menu=menu_bar)

    def _show_about(self) -> None:
        messagebox.showinfo(
            "About MCEA",
            "MCEA - Minecraft Creator for Easy Addons\n\n"
            "A project generator for Paper/Purpur/Spigot Minecraft "
            "plugins. MCEA creates a complete IntelliJ IDEA project "
            "ready to be opened and developed. It does not compile "
            "plugins itself.",
        )

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        """Build the overall window layout: a scrollable content area
        on top and a fixed row of action buttons at the bottom."""

        # Scrollable content area holds every section so the window can
        # be resized smaller without clipping any widgets.
        self.content = ctk.CTkScrollableFrame(self, corner_radius=CORNER_RADIUS)
        self.content.pack(side="top", fill="both", expand=True, padx=8, pady=(8, 0))
        self.content.grid_columnconfigure(0, weight=1, uniform="col")
        self.content.grid_columnconfigure(1, weight=1, uniform="col")

        left_column = ctk.CTkFrame(self.content, corner_radius=CORNER_RADIUS, fg_color="transparent")
        left_column.grid(row=0, column=0, sticky="new", padx=(0, 6))

        right_column = ctk.CTkFrame(self.content, corner_radius=CORNER_RADIUS, fg_color="transparent")
        right_column.grid(row=0, column=1, sticky="new", padx=(6, 0))

        self._build_project_section(left_column)
        self._build_minecraft_section(right_column)
        self._build_generate_section(right_column)
        self._build_managers_section(right_column)
        self._build_apis_section(right_column)

        self._build_buttons_bar()

    def _section_frame(self, parent, title: str) -> ctk.CTkFrame:
        """Create a bordered, titled section frame (old-school
        "group box" look)."""
        outer = ctk.CTkFrame(parent, corner_radius=CORNER_RADIUS, border_width=BORDER_WIDTH)
        outer.pack(side="top", fill="x", expand=False, pady=(0, 10))

        title_label = ctk.CTkLabel(
            outer, text=title, font=ctk.CTkFont(size=13, weight="bold"), anchor="w"
        )
        title_label.pack(side="top", fill="x", padx=8, pady=(6, 2))

        body = ctk.CTkFrame(outer, corner_radius=CORNER_RADIUS, fg_color="transparent")
        body.pack(side="top", fill="x", padx=8, pady=(0, 8))
        return body

    def _labelled_entry(self, parent, row: int, label: str, variable: tk.StringVar) -> None:
        """Add a "Label: [Entry]" row inside a grid-based body frame."""
        parent.grid_columnconfigure(1, weight=1)
        label_widget = ctk.CTkLabel(parent, text=label, anchor="w", width=110)
        label_widget.grid(row=row, column=0, sticky="w", pady=3, padx=(0, 6))
        entry = ctk.CTkEntry(parent, textvariable=variable, corner_radius=CORNER_RADIUS)
        entry.grid(row=row, column=1, sticky="ew", pady=3)

    def _labelled_combo(
        self, parent, row: int, label: str, variable: tk.StringVar, values: list[str]
    ) -> None:
        """Add a "Label: [Combobox]" row inside a grid-based body frame."""
        parent.grid_columnconfigure(1, weight=1)
        label_widget = ctk.CTkLabel(parent, text=label, anchor="w", width=110)
        label_widget.grid(row=row, column=0, sticky="w", pady=3, padx=(0, 6))
        combo = ctk.CTkComboBox(
            parent, variable=variable, values=values, corner_radius=CORNER_RADIUS
        )
        combo.grid(row=row, column=1, sticky="ew", pady=3)

    # -- Project section --------------------------------------------------

    def _build_project_section(self, parent) -> None:
        body = self._section_frame(parent, "Project")

        parent2 = body
        self._labelled_entry(parent2, 0, "Plugin Name", self.var_plugin_name)
        self._labelled_entry(parent2, 1, "Package Name", self.var_package_name)
        self._labelled_entry(parent2, 2, "Main Class", self.var_main_class)
        self._labelled_entry(parent2, 3, "Version", self.var_version)
        self._labelled_entry(parent2, 4, "Author", self.var_author)
        self._labelled_entry(parent2, 5, "Description", self.var_description)
        self._labelled_entry(parent2, 6, "Website", self.var_website)

        # Output directory with Browse... button (needed so MCEA knows
        # where to place the generated project).
        row = 7
        label_widget = ctk.CTkLabel(parent2, text="Output Directory", anchor="w", width=110)
        label_widget.grid(row=row, column=0, sticky="w", pady=3, padx=(0, 6))

        path_frame = ctk.CTkFrame(parent2, fg_color="transparent")
        path_frame.grid(row=row, column=1, sticky="ew", pady=3)
        path_frame.grid_columnconfigure(0, weight=1)

        entry = ctk.CTkEntry(
            path_frame, textvariable=self.var_output_dir, corner_radius=CORNER_RADIUS
        )
        entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        browse_button = ctk.CTkButton(
            path_frame,
            text="Browse...",
            width=80,
            corner_radius=CORNER_RADIUS,
            command=self._on_browse_output_dir,
        )
        browse_button.grid(row=0, column=1, sticky="e")

    def _on_browse_output_dir(self) -> None:
        chosen = filedialog.askdirectory(title="Choose output directory")
        if chosen:
            self.var_output_dir.set(chosen)

    # -- Minecraft section --------------------------------------------------

    def _build_minecraft_section(self, parent) -> None:
        body = self._section_frame(parent, "Minecraft")

        self._labelled_combo(body, 0, "API", self.var_api, API_OPTIONS)
        self._labelled_combo(body, 1, "Minecraft Version", self.var_mc_version, MC_VERSIONS)
        self._labelled_combo(body, 2, "Java Version", self.var_java_version, JAVA_VERSIONS)
        self._labelled_combo(body, 3, "Build System", self.var_build_system, BUILD_SYSTEM_OPTIONS)

    # -- Generate section (checkboxes) --------------------------------------------------

    def _build_generate_section(self, parent) -> None:
        body = self._section_frame(parent, "Generate")

        checks = [
            ("plugin.yml", self.var_gen_plugin_yml),
            ("config.yml", self.var_gen_config_yml),
            ("messages.yml", self.var_gen_messages_yml),
            ("permissions.yml", self.var_gen_permissions_yml),
            ("README.md", self.var_gen_readme),
            ("LICENSE", self.var_gen_license),
        ]
        self._build_checkbox_grid(body, checks, columns=2)

    # -- Managers section (checkboxes) --------------------------------------------------

    def _build_managers_section(self, parent) -> None:
        body = self._section_frame(parent, "Managers")

        checks = [
            ("CommandManager", self.var_use_command_manager),
            ("ListenerManager", self.var_use_listener_manager),
            ("ConfigManager", self.var_use_config_manager),
            ("FileManager", self.var_use_file_manager),
            ("MessageManager", self.var_use_message_manager),
        ]
        self._build_checkbox_grid(body, checks, columns=2)

    # -- Optional APIs section (checkboxes) --------------------------------------------------

    def _build_apis_section(self, parent) -> None:
        body = self._section_frame(parent, "Optional APIs")

        checks = [
            ("Vault", self.var_use_vault),
            ("PlaceholderAPI", self.var_use_placeholderapi),
            ("LuckPerms API", self.var_use_luckperms),
            ("Adventure API", self.var_use_adventure),
        ]
        self._build_checkbox_grid(body, checks, columns=2)

    def _build_checkbox_grid(self, parent, checks: list[tuple[str, tk.BooleanVar]], columns: int) -> None:
        """Lay out a list of (label, BooleanVar) pairs into a grid of
        checkboxes."""
        for index, (label, variable) in enumerate(checks):
            row = index // columns
            column = index % columns
            checkbox = ctk.CTkCheckBox(
                parent, text=label, variable=variable, corner_radius=CORNER_RADIUS
            )
            checkbox.grid(row=row, column=column, sticky="w", padx=(0, 12), pady=3)

    # -- Bottom button bar --------------------------------------------------

    def _build_buttons_bar(self) -> None:
        bar = ctk.CTkFrame(self, corner_radius=CORNER_RADIUS)
        bar.pack(side="bottom", fill="x", padx=8, pady=8)

        generate_button = ctk.CTkButton(
            bar, text="Generate Project", corner_radius=CORNER_RADIUS,
            command=self._on_generate, width=150,
        )
        generate_button.pack(side="left", padx=(4, 4), pady=6)

        open_folder_button = ctk.CTkButton(
            bar, text="Open Project Folder", corner_radius=CORNER_RADIUS,
            command=self._on_open_folder, width=150,
        )
        open_folder_button.pack(side="left", padx=4, pady=6)

        reset_button = ctk.CTkButton(
            bar, text="Reset", corner_radius=CORNER_RADIUS,
            command=self._on_reset, width=100,
        )
        reset_button.pack(side="left", padx=4, pady=6)

        exit_button = ctk.CTkButton(
            bar, text="Exit", corner_radius=CORNER_RADIUS,
            command=self._on_exit, width=100, fg_color="#8a2b2b", hover_color="#6e2222",
        )
        exit_button.pack(side="right", padx=4, pady=6)

    # ------------------------------------------------------------------
    # Settings persistence
    # ------------------------------------------------------------------

    def _load_settings_into_form(self) -> None:
        """Load the last used settings from disk and populate every
        form field."""
        data = self.settings.load()

        self.var_output_dir.set(data["output_dir"])
        self.var_plugin_name.set(data["plugin_name"])
        self.var_package_name.set(data["package_name"])
        self.var_main_class.set(data["main_class"])
        self.var_version.set(data["version"])
        self.var_author.set(data["author"])
        self.var_description.set(data["description"])
        self.var_website.set(data["website"])

        self.var_api.set(data["api"])
        self.var_mc_version.set(data["mc_version"])
        self.var_java_version.set(data["java_version"])
        self.var_build_system.set(data["build_system"])

        self.var_gen_plugin_yml.set(data["gen_plugin_yml"])
        self.var_gen_config_yml.set(data["gen_config_yml"])
        self.var_gen_messages_yml.set(data["gen_messages_yml"])
        self.var_gen_permissions_yml.set(data["gen_permissions_yml"])
        self.var_gen_readme.set(data["gen_readme"])
        self.var_gen_license.set(data["gen_license"])

        self.var_use_command_manager.set(data["use_command_manager"])
        self.var_use_listener_manager.set(data["use_listener_manager"])
        self.var_use_config_manager.set(data["use_config_manager"])
        self.var_use_file_manager.set(data["use_file_manager"])
        self.var_use_message_manager.set(data["use_message_manager"])

        self.var_use_vault.set(data["use_vault"])
        self.var_use_placeholderapi.set(data["use_placeholderapi"])
        self.var_use_luckperms.set(data["use_luckperms"])
        self.var_use_adventure.set(data["use_adventure"])

    def _collect_form_values(self) -> dict:
        """Collect every current form value into a plain dictionary,
        suitable both for persistence and for building a ProjectConfig."""
        return {
            "output_dir": self.var_output_dir.get().strip(),
            "plugin_name": self.var_plugin_name.get().strip(),
            "package_name": self.var_package_name.get().strip(),
            "main_class": self.var_main_class.get().strip(),
            "version": self.var_version.get().strip(),
            "author": self.var_author.get().strip(),
            "description": self.var_description.get().strip(),
            "website": self.var_website.get().strip(),
            "api": self.var_api.get().strip(),
            "mc_version": self.var_mc_version.get().strip(),
            "java_version": self.var_java_version.get().strip(),
            "build_system": self.var_build_system.get().strip(),
            "gen_plugin_yml": bool(self.var_gen_plugin_yml.get()),
            "gen_config_yml": bool(self.var_gen_config_yml.get()),
            "gen_messages_yml": bool(self.var_gen_messages_yml.get()),
            "gen_permissions_yml": bool(self.var_gen_permissions_yml.get()),
            "gen_readme": bool(self.var_gen_readme.get()),
            "gen_license": bool(self.var_gen_license.get()),
            "use_command_manager": bool(self.var_use_command_manager.get()),
            "use_listener_manager": bool(self.var_use_listener_manager.get()),
            "use_config_manager": bool(self.var_use_config_manager.get()),
            "use_file_manager": bool(self.var_use_file_manager.get()),
            "use_message_manager": bool(self.var_use_message_manager.get()),
            "use_vault": bool(self.var_use_vault.get()),
            "use_placeholderapi": bool(self.var_use_placeholderapi.get()),
            "use_luckperms": bool(self.var_use_luckperms.get()),
            "use_adventure": bool(self.var_use_adventure.get()),
        }

    # ------------------------------------------------------------------
    # Validation + config building
    # ------------------------------------------------------------------

    def _build_config_or_show_error(self) -> ProjectConfig | None:
        """Validate every form field. Returns a ProjectConfig if all
        fields are valid, otherwise shows an error dialog and returns
        None."""
        values = self._collect_form_values()

        checks = [
            validators.validate_output_dir(values["output_dir"]),
            validators.validate_plugin_name(values["plugin_name"]),
            validators.validate_package_name(values["package_name"]),
            validators.validate_class_name(values["main_class"]),
            validators.validate_version(values["version"]),
            validators.validate_not_empty(values["author"], "Author"),
            validators.validate_not_empty(values["description"], "Description"),
        ]

        for is_valid, message in checks:
            if not is_valid:
                messagebox.showerror("Invalid Input", message)
                return None

        if values["api"] not in API_OPTIONS:
            messagebox.showerror("Invalid Input", "Please choose a valid API.")
            return None

        if values["build_system"] not in BUILD_SYSTEM_OPTIONS:
            messagebox.showerror("Invalid Input", "Please choose a valid build system.")
            return None

        if not values["mc_version"]:
            messagebox.showerror("Invalid Input", "Please choose a Minecraft version.")
            return None

        if not values["java_version"]:
            messagebox.showerror("Invalid Input", "Please choose a Java version.")
            return None

        output_dir = Path(values["output_dir"])
        if not output_dir.exists():
            messagebox.showerror(
                "Invalid Input", f"The output directory does not exist:\n{output_dir}"
            )
            return None

        return ProjectConfig(
            output_dir=output_dir,
            plugin_name=values["plugin_name"],
            package_name=values["package_name"],
            main_class=values["main_class"],
            version=values["version"],
            author=values["author"],
            description=values["description"],
            website=values["website"],
            api=values["api"],
            mc_version=values["mc_version"],
            java_version=values["java_version"],
            build_system=values["build_system"],
            gen_plugin_yml=values["gen_plugin_yml"],
            gen_config_yml=values["gen_config_yml"],
            gen_messages_yml=values["gen_messages_yml"],
            gen_permissions_yml=values["gen_permissions_yml"],
            gen_readme=values["gen_readme"],
            gen_license=values["gen_license"],
            use_command_manager=values["use_command_manager"],
            use_listener_manager=values["use_listener_manager"],
            use_config_manager=values["use_config_manager"],
            use_file_manager=values["use_file_manager"],
            use_message_manager=values["use_message_manager"],
            use_vault=values["use_vault"],
            use_placeholderapi=values["use_placeholderapi"],
            use_luckperms=values["use_luckperms"],
            use_adventure=values["use_adventure"],
        )

    # ------------------------------------------------------------------
    # Button callbacks
    # ------------------------------------------------------------------

    def _on_generate(self) -> None:
        config = self._build_config_or_show_error()
        if config is None:
            return

        generator = ProjectGenerator(config)
        try:
            project_root = generator.generate()
        except ProjectGeneratorError as error:
            messagebox.showerror("Generation Failed", str(error))
            return
        except OSError as error:
            messagebox.showerror("Generation Failed", f"An unexpected error occurred:\n{error}")
            return

        self._last_generated_project = project_root
        self.settings.save(self._collect_form_values())

        messagebox.showinfo(
            "Project Generated",
            f"The project '{config.plugin_name}' was generated successfully!\n\n"
            f"Location:\n{project_root}\n\n"
            "Open this folder in IntelliJ IDEA and choose 'Open Project' "
            "to start coding.",
        )

    def _on_open_folder(self) -> None:
        target = self._last_generated_project
        if target is None:
            # Fall back to the output directory currently typed in the form.
            output_dir_str = self.var_output_dir.get().strip()
            if not output_dir_str:
                messagebox.showwarning(
                    "No Project Yet",
                    "No project has been generated yet in this session, and "
                    "no output directory is set.",
                )
                return
            target = Path(output_dir_str)

        if not target.exists():
            messagebox.showwarning("Folder Not Found", f"This folder does not exist:\n{target}")
            return

        self._open_folder_in_file_manager(target)

    @staticmethod
    def _open_folder_in_file_manager(path: Path) -> None:
        """Open the given folder in the operating system's file manager."""
        try:
            if sys.platform.startswith("win"):
                subprocess.Popen(["explorer", str(path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except OSError as error:
            messagebox.showerror("Error", f"Could not open folder:\n{error}")

    def _on_reset(self) -> None:
        answer = messagebox.askyesno(
            "Reset Form", "Reset all fields to their default values?"
        )
        if not answer:
            return

        defaults = AppSettings.DEFAULTS
        self.settings.save(defaults)
        self._load_settings_into_form()

    def _on_exit(self) -> None:
        self.settings.save(self._collect_form_values())
        self.destroy()
