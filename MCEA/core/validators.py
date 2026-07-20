"""
core/validators.py
--------------------
Validation helpers used before generating a project. Every function
returns a tuple (is_valid: bool, error_message: str). The error message
is empty when is_valid is True.

Keeping validation in a dedicated module makes it easy to unit test and
keeps the UI layer free of business rules.
"""

import re

# Words that cannot be used as a Java identifier (package segment,
# class name, etc.) because they are reserved by the Java language.
JAVA_RESERVED_WORDS = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch",
    "char", "class", "const", "continue", "default", "do", "double",
    "else", "enum", "extends", "final", "finally", "float", "for",
    "goto", "if", "implements", "import", "instanceof", "int",
    "interface", "long", "native", "new", "package", "private",
    "protected", "public", "return", "short", "static", "strictfp",
    "super", "switch", "synchronized", "this", "throw", "throws",
    "transient", "try", "void", "volatile", "while", "true", "false",
    "null", "var", "record", "yield",
}

# A plugin name may only contain letters, digits, underscores and
# hyphens, and must start with a letter. Spaces are disallowed because
# plugin.yml "name" values should not contain whitespace.
PLUGIN_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")

# A single Java identifier segment: starts with a letter or underscore,
# followed by letters, digits or underscores.
JAVA_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# Simple version pattern: digits, letters, dots and hyphens.
VERSION_PATTERN = re.compile(r"^[A-Za-z0-9._-]+$")


def validate_plugin_name(name: str) -> tuple[bool, str]:
    """Validate the plugin name field."""
    name = name.strip()
    if not name:
        return False, "Plugin name cannot be empty."
    if len(name) > 64:
        return False, "Plugin name is too long (max 64 characters)."
    if not PLUGIN_NAME_PATTERN.match(name):
        return False, (
            "Plugin name may only contain letters, digits, underscores "
            "and hyphens, and must start with a letter."
        )
    return True, ""


def validate_package_name(package_name: str) -> tuple[bool, str]:
    """Validate a Java package name such as 'com.example.myplugin'."""
    package_name = package_name.strip()
    if not package_name:
        return False, "Package name cannot be empty."
    if package_name.startswith(".") or package_name.endswith("."):
        return False, "Package name cannot start or end with a dot."
    if ".." in package_name:
        return False, "Package name cannot contain two consecutive dots."

    segments = package_name.split(".")
    for segment in segments:
        if not JAVA_IDENTIFIER_PATTERN.match(segment):
            return False, (
                f"Invalid package segment '{segment}'. Each segment must "
                "start with a letter or underscore and contain only "
                "letters, digits or underscores."
            )
        if segment.lower() in JAVA_RESERVED_WORDS:
            return False, f"'{segment}' is a reserved Java keyword."
        if segment != segment.lower():
            return False, (
                f"Package segment '{segment}' should be lowercase "
                "(Java naming convention)."
            )
    return True, ""


def validate_class_name(class_name: str) -> tuple[bool, str]:
    """Validate the main class name, e.g. 'MyPlugin'."""
    class_name = class_name.strip()
    if not class_name:
        return False, "Main class name cannot be empty."
    if not JAVA_IDENTIFIER_PATTERN.match(class_name):
        return False, (
            "Main class name must start with a letter or underscore and "
            "contain only letters, digits or underscores."
        )
    if class_name.lower() in JAVA_RESERVED_WORDS:
        return False, f"'{class_name}' is a reserved Java keyword."
    if not class_name[0].isupper():
        return False, "Main class name should start with an uppercase letter."
    return True, ""


def validate_version(version: str) -> tuple[bool, str]:
    """Validate the plugin version string."""
    version = version.strip()
    if not version:
        return False, "Version cannot be empty."
    if not VERSION_PATTERN.match(version):
        return False, (
            "Version may only contain letters, digits, dots, underscores "
            "and hyphens."
        )
    return True, ""


def validate_not_empty(value: str, field_label: str) -> tuple[bool, str]:
    """Generic non-empty validator used for Author, Description, etc."""
    if not value or not value.strip():
        return False, f"{field_label} cannot be empty."
    return True, ""


def validate_output_dir(path_str: str) -> tuple[bool, str]:
    """Validate that an output directory has been chosen."""
    if not path_str or not path_str.strip():
        return False, "Please choose an output directory."
    return True, ""
