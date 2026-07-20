# MCEA - Minecraft Creator for Easy Addons

MCEA is a desktop project generator for Paper/Purpur/Spigot Minecraft
plugins. It does **not** compile plugins — it generates a complete,
ready-to-open Mode Frame, so all you have to do is click
**Open Project** in IntelliJ and start coding(or Other coding Programs).

## Requirements(Only Python Codes)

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

   or Start main.exe/mcea.exe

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

Example Images:

<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/9dcae170-8b89-4ec8-af8e-95de11ab22e2" />

<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/6f62915d-5258-489f-8459-9f6c36cd3bb4" />

<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/2f83fb65-d0ce-487d-8c14-aa6e340cb060" />

<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/0643bcd0-c08a-4d81-b2c3-06178f55ad94" />

<img width="1440" height="900" alt="image" src="https://github.com/user-attachments/assets/ad0fd5f2-a7fb-4825-9eb2-df6de6e5ffc1" />


Created by Yt @imentity
