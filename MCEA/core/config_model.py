"""
core/config_model.py
---------------------
Defines the ProjectConfig dataclass, which represents every option the
user can set inside the MCEA main window. A single instance of this
class is passed from the UI layer into the ProjectGenerator, which is
the only piece of code that turns it into real files on disk.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ProjectConfig:
    """Holds every setting required to generate a Paper/Purpur/Spigot
    plugin project."""

    # --- Project section -------------------------------------------------
    output_dir: Path
    plugin_name: str
    package_name: str
    main_class: str
    version: str
    author: str
    description: str
    website: str

    # --- Minecraft section -------------------------------------------------
    api: str            # "Paper", "Purpur" or "Spigot"
    mc_version: str
    java_version: str
    build_system: str    # "Gradle Kotlin DSL" or "Maven"

    # --- Generate section (files) -------------------------------------------------
    gen_plugin_yml: bool = True
    gen_config_yml: bool = True
    gen_messages_yml: bool = True
    gen_permissions_yml: bool = True
    gen_readme: bool = True
    gen_license: bool = True

    # --- Managers section -------------------------------------------------
    use_command_manager: bool = True
    use_listener_manager: bool = True
    use_config_manager: bool = True
    use_file_manager: bool = False
    use_message_manager: bool = False

    # --- Optional APIs section -------------------------------------------------
    use_vault: bool = False
    use_placeholderapi: bool = False
    use_luckperms: bool = False
    use_adventure: bool = False

    @property
    def package_path(self) -> str:
        """Return the package name converted into a relative folder path,
        e.g. 'com.example.myplugin' -> 'com/example/myplugin'."""
        return self.package_name.replace(".", "/")

    @property
    def project_root(self) -> Path:
        """Absolute path of the folder that will contain the generated
        IntelliJ project."""
        return Path(self.output_dir) / self.plugin_name

    @property
    def main_class_fqn(self) -> str:
        """Fully qualified name of the main class, e.g.
        'com.example.myplugin.MyPlugin'."""
        return f"{self.package_name}.{self.main_class}"
