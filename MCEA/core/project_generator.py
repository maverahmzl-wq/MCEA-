"""
core/project_generator.py
---------------------------
The ProjectGenerator is the only class that touches the filesystem.
Given a ProjectConfig, it creates every folder and every file required
for a complete, ready-to-open IntelliJ IDEA project for a Paper/Purpur/
Spigot plugin.

pathlib is used exclusively for filesystem paths, as requested.
"""

from pathlib import Path

from core.config_model import ProjectConfig
from templates import java_templates as jt
from templates import yaml_templates as yt
from templates import build_templates as bt
from templates import doc_templates as dt


class ProjectGeneratorError(Exception):
    """Raised when the project cannot be generated (e.g. the target
    folder already exists)."""


class ProjectGenerator:
    """Generates a complete Paper/Purpur/Spigot plugin project on disk
    from a ProjectConfig instance."""

    def __init__(self, config: ProjectConfig):
        self.config = config

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self) -> Path:
        """Generate the full project and return the path to the project
        root folder."""
        project_root = self.config.project_root

        if project_root.exists() and any(project_root.iterdir()):
            raise ProjectGeneratorError(
                f"The folder '{project_root}' already exists and is not "
                "empty. Please choose a different plugin name or output "
                "directory."
            )

        java_root, resources_root = self._create_directory_tree(project_root)
        self._write_build_files(project_root)
        self._write_resource_files(resources_root)
        self._write_java_files(java_root)
        self._write_documentation_files(project_root)
        self._write_gitignore(project_root)

        return project_root

    # ------------------------------------------------------------------
    # Directory tree
    # ------------------------------------------------------------------

    def _create_directory_tree(self, project_root: Path) -> tuple[Path, Path]:
        """Create every folder required by the project and return the
        (java_root, resources_root) paths."""
        config = self.config

        java_root = project_root / "src" / "main" / "java" / Path(config.package_path)
        resources_root = project_root / "src" / "main" / "resources"

        directories = [
            project_root,
            java_root,
            resources_root,
            java_root / "commands",
            java_root / "listeners",
            java_root / "managers",
            java_root / "utils",
            java_root / "api",
            java_root / "storage",
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

        return java_root, resources_root

    # ------------------------------------------------------------------
    # Build system files
    # ------------------------------------------------------------------

    def _write_build_files(self, project_root: Path) -> None:
        config = self.config

        if config.build_system == "Gradle Kotlin DSL":
            self._write(project_root / "build.gradle.kts", bt.generate_gradle_build_kts(config))
            self._write(project_root / "settings.gradle.kts", bt.generate_settings_gradle_kts(config))
            self._write(project_root / "gradle.properties", bt.generate_gradle_properties(config))
        else:  # Maven
            self._write(project_root / "pom.xml", bt.generate_pom_xml(config))

    # ------------------------------------------------------------------
    # Resource files (src/main/resources)
    # ------------------------------------------------------------------

    def _write_resource_files(self, resources_root: Path) -> None:
        config = self.config

        if config.gen_plugin_yml:
            self._write(resources_root / "plugin.yml", yt.generate_plugin_yml(config))

        if config.gen_config_yml:
            self._write(resources_root / "config.yml", yt.generate_config_yml(config))

        if config.gen_messages_yml:
            self._write(resources_root / "messages.yml", yt.generate_messages_yml(config))

        if config.gen_permissions_yml:
            self._write(resources_root / "permissions.yml", yt.generate_permissions_yml(config))

    # ------------------------------------------------------------------
    # Java source files
    # ------------------------------------------------------------------

    def _write_java_files(self, java_root: Path) -> None:
        config = self.config

        # Main plugin class.
        self._write(java_root / f"{config.main_class}.java", jt.main_class(config))

        # Managers.
        if config.use_command_manager:
            self._write(java_root / "commands" / "CommandManager.java", jt.command_manager(config))
            self._write(java_root / "commands" / "MainCommand.java", jt.example_command(config))

        if config.use_listener_manager:
            self._write(java_root / "listeners" / "ListenerManager.java", jt.listener_manager(config))
            self._write(java_root / "listeners" / "PlayerJoinListener.java", jt.example_listener(config))

        if config.use_config_manager:
            self._write(java_root / "managers" / "ConfigManager.java", jt.config_manager(config))

        if config.use_file_manager:
            self._write(java_root / "managers" / "FileManager.java", jt.file_manager(config))

        if config.use_message_manager:
            self._write(java_root / "managers" / "MessageManager.java", jt.message_manager(config))

        # Always generate a small utility class and the storage layer
        # placeholder, since every project benefits from having them.
        self._write(java_root / "utils" / "StringUtils.java", jt.util_class(config))
        self._write(java_root / "storage" / "StorageManager.java", jt.storage_manager(config))

        # Optional third-party API hooks.
        if config.use_vault:
            self._write(java_root / "api" / "VaultHook.java", jt.vault_api(config))

        if config.use_placeholderapi:
            self._write(java_root / "api" / "PlaceholderAPIHook.java", jt.placeholder_api(config))

        if config.use_luckperms:
            self._write(java_root / "api" / "LuckPermsHook.java", jt.luckperms_api(config))

        if config.use_adventure:
            self._write(java_root / "api" / "AdventureUtils.java", jt.adventure_utils(config))

    # ------------------------------------------------------------------
    # Documentation files
    # ------------------------------------------------------------------

    def _write_documentation_files(self, project_root: Path) -> None:
        config = self.config

        if config.gen_readme:
            self._write(project_root / "README.md", dt.generate_readme(config))

        if config.gen_license:
            self._write(project_root / "LICENSE", dt.generate_license(config))

    def _write_gitignore(self, project_root: Path) -> None:
        self._write(project_root / ".gitignore", bt.generate_gitignore())

    # ------------------------------------------------------------------
    # Low level helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _write(path: Path, content: str) -> None:
        """Write text content to a file using UTF-8 encoding, creating
        parent directories if necessary."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
