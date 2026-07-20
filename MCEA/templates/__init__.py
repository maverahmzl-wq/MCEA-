"""
templates package
------------------
Contains every text template MCEA can render: Java source files,
YAML resource files, build system files (Gradle/Maven) and
documentation files (README, LICENSE).

Each module exposes plain functions that take a ProjectConfig and
return a string with the rendered file content. No file I/O happens
in this package; writing to disk is the responsibility of
core.project_generator.ProjectGenerator.
"""
