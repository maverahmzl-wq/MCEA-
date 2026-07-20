"""
templates/yaml_templates.py
------------------------------
Generates every YAML resource file for the plugin: plugin.yml,
config.yml, messages.yml and permissions.yml.
"""

from core.config_model import ProjectConfig


def generate_plugin_yml(config: ProjectConfig) -> str:
    """Render plugin.yml, the file the server uses to identify and load
    the plugin."""

    permissions_block = ""
    if config.use_command_manager:
        plugin_lower = config.plugin_name.lower()
        permissions_block = f"""
permissions:
  {plugin_lower}.use:
    description: Allows usage of the base /{plugin_lower} command.
    default: true
  {plugin_lower}.admin:
    description: Grants access to administrative features of {config.plugin_name}.
    default: op
"""

    commands_block = ""
    if config.use_command_manager:
        plugin_lower = config.plugin_name.lower()
        commands_block = f"""
commands:
  {plugin_lower}:
    description: Main command for {config.plugin_name}.
    usage: /{plugin_lower}
"""

    depend_block = ""
    soft_depends = []
    if config.use_vault:
        soft_depends.append("Vault")
    if config.use_placeholderapi:
        soft_depends.append("PlaceholderAPI")
    if config.use_luckperms:
        soft_depends.append("LuckPerms")
    if soft_depends:
        formatted = ", ".join(f'"{name}"' for name in soft_depends)
        depend_block = f"\nsoftdepend: [{formatted}]\n"

    website_line = f"website: {config.website}\n" if config.website.strip() else ""

    return f"""name: {config.plugin_name}
version: '{config.version}'
main: {config.main_class_fqn}
api-version: '{config.mc_version}'
author: {config.author}
description: '{config.description}'
{website_line}{depend_block}{commands_block}{permissions_block}"""


def generate_config_yml(config: ProjectConfig) -> str:
    """Render the default config.yml file."""
    return f"""# Configuration file for {config.plugin_name}
# Generated with MCEA (Minecraft Creator for Easy Addons)

# General settings
settings:
  language: en
  debug: false

# Enable or disable specific plugin features here.
features:
  example-feature: true

# Do not edit unless you know what you are doing.
config-version: 1
"""


def generate_messages_yml(config: ProjectConfig) -> str:
    """Render the default messages.yml file, used by MessageManager."""
    plugin_lower = config.plugin_name.lower()
    return f"""# Message file for {config.plugin_name}
# Color codes use '&', e.g. &a for green, &c for red.
# Generated with MCEA (Minecraft Creator for Easy Addons)

prefix: '&8[&6{config.plugin_name}&8] &7'

general:
  no-permission: '&cYou do not have permission to do that.'
  player-only: '&cOnly players can use this command.'
  reload-success: '&aConfiguration reloaded successfully.'
  unknown-command: '&cUnknown command. Use /{plugin_lower} for help.'
"""


def generate_permissions_yml(config: ProjectConfig) -> str:
    """Render a standalone permissions.yml documentation file.

    This is not read directly by Bukkit (permissions actually live in
    plugin.yml), but it gives the developer a single place to document
    every permission node used across the project.
    """
    plugin_lower = config.plugin_name.lower()
    return f"""# Permission reference for {config.plugin_name}
# NOTE: this file is documentation only. Real permission nodes must
# also be declared inside plugin.yml for the server to register them.

permissions:
  {plugin_lower}.use:
    description: Base permission to use {config.plugin_name}.
    default: true
  {plugin_lower}.admin:
    description: Access to administrative commands and features.
    default: op
  {plugin_lower}.reload:
    description: Allows reloading the plugin configuration.
    default: op
"""
