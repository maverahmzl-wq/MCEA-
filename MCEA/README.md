# MCEA - Minecraft Creator for Easy Addons

MCEA is a desktop project generator for Paper/Purpur/Spigot Minecraft
plugins. It does **not** compile plugins — it generates a complete,
ready-to-open IntelliJ IDEA project, so all you have to do is click
**Open Project** in IntelliJ and start coding.

## Requirements

- Python 3.13
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) (see `requirements.txt`)
- No internet connection required to run the app itself. An internet
  connection is only needed later, when IntelliJ/Gradle/Maven download
  the actual Paper/Purpur/Spigot API and any optional dependencies
  during the build.

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
python main.py
```

A splash screen appears first while MCEA loads its internal templates,
then the main window opens.

## Using MCEA

1. Fill in the **Project** section (plugin name, package name, main
   class, version, author, description, website, output directory).
2. Choose your **Minecraft** settings (API, Minecraft version, Java
   version, build system).
3. Select which files to generate, which manager classes to include,
   and which optional third-party APIs to hook into.
4. Click **Generate Project**.
5. Click **Open Project Folder**, then open that folder in IntelliJ
   IDEA and choose **Open Project**.

Your last used settings are remembered automatically and restored the
next time you launch MCEA.

## Project Layout

```
MCEA/
    main.py                 Application entry point
    splash_screen.py         Startup splash screen
    core/
        config_model.py       ProjectConfig dataclass
        validators.py         Input validation
        app_config.py         Persisted "last used settings"
        project_generator.py  Writes the generated project to disk
    templates/
        template_loader.py    Drives the splash screen progress bar
        java_templates.py     Java source file templates
        yaml_templates.py     plugin.yml / config.yml / messages.yml / permissions.yml
        build_templates.py    Gradle (Kotlin DSL) / Maven build files
        doc_templates.py      README.md / LICENSE
    ui/
        main_window.py         Main application window
```
