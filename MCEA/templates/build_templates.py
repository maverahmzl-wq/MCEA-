"""
templates/build_templates.py
------------------------------
Generates build system files for the generated IntelliJ project:
Gradle (Kotlin DSL) or Maven, depending on what the user picked in the
"Build System" combobox. Also generates a sensible .gitignore.
"""

from core.config_model import ProjectConfig

# Maps the API combobox choice to its Maven/Gradle repository and
# dependency coordinates.
_API_REPOSITORIES = {
    "Paper": ("https://repo.papermc.io/repository/maven-public/",),
    "Purpur": (
        "https://repo.papermc.io/repository/maven-public/",
        "https://repo.purpurmc.org/snapshots",
    ),
    "Spigot": ("https://hub.spigotmc.org/nexus/content/repositories/snapshots/",),
}

_API_ARTIFACTS = {
    "Paper": ("io.papermc.paper", "paper-api"),
    "Purpur": ("org.purpurmc.purpur", "purpur-api"),
    "Spigot": ("org.spigotmc", "spigot-api"),
}


def _api_dependency_version(config: ProjectConfig) -> str:
    """Return the version string used for the server API dependency."""
    return f"{config.mc_version}-R0.1-SNAPSHOT"


def generate_gradle_build_kts(config: ProjectConfig) -> str:
    """Render build.gradle.kts (Gradle Kotlin DSL)."""

    group_id, artifact_id = _API_ARTIFACTS[config.api]
    api_version = _api_dependency_version(config)
    repos = _API_REPOSITORIES[config.api]
    repos_block = "\n".join(f'    maven("{url}")' for url in repos)

    extra_dependencies = []
    extra_repositories = []

    if config.use_vault:
        extra_repositories.append('    maven("https://jitpack.io")')
        extra_dependencies.append(
            '    compileOnly("com.github.MilkBowl:VaultAPI:1.7")'
        )
    if config.use_placeholderapi:
        extra_repositories.append(
            '    maven("https://repo.extendedclip.com/content/repositories/placeholderapi/")'
        )
        extra_dependencies.append(
            '    compileOnly("me.clip:placeholderapi:2.11.6")'
        )
    if config.use_luckperms:
        extra_repositories.append('    maven("https://repo.lucko.me/")')
        extra_dependencies.append(
            '    compileOnly("net.luckperms:api:5.4")'
        )
    if config.use_adventure:
        extra_dependencies.append(
            '    compileOnly("net.kyori:adventure-api:4.17.0")'
        )
        extra_dependencies.append(
            '    compileOnly("net.kyori:adventure-text-minimessage:4.17.0")'
        )

    extra_repos_block = ("\n" + "\n".join(extra_repositories)) if extra_repositories else ""
    extra_deps_block = ("\n" + "\n".join(extra_dependencies)) if extra_dependencies else ""

    return f"""import org.gradle.api.tasks.compile.JavaCompile

plugins {{
    id("java")
}}

group = "{config.package_name}"
version = "{config.version}"
description = "{config.description}"

repositories {{
    mavenCentral()
{repos_block}{extra_repos_block}
}}

dependencies {{
    compileOnly("{group_id}:{artifact_id}:{api_version}"){extra_deps_block}
}}

java {{
    toolchain {{
        languageVersion.set(JavaLanguageVersion.of({config.java_version}))
    }}
}}

tasks.withType<JavaCompile> {{
    options.encoding = "UTF-8"
}}

tasks.processResources {{
    filteringCharset = "UTF-8"
}}
"""


def generate_settings_gradle_kts(config: ProjectConfig) -> str:
    """Render settings.gradle.kts."""
    return f"""rootProject.name = "{config.plugin_name}"
"""


def generate_gradle_properties(config: ProjectConfig) -> str:
    """Render gradle.properties with sensible defaults."""
    return """# Gradle properties for this project.
org.gradle.jvmargs=-Xmx1024m
org.gradle.parallel=true
org.gradle.caching=true
"""


def generate_pom_xml(config: ProjectConfig) -> str:
    """Render pom.xml (Maven)."""

    group_id, artifact_id = _API_ARTIFACTS[config.api]
    api_version = _api_dependency_version(config)
    repos = _API_REPOSITORIES[config.api]

    repo_entries = []
    for index, url in enumerate(repos):
        repo_entries.append(f"""        <repository>
            <id>server-api-repo-{index}</id>
            <url>{url}</url>
        </repository>""")

    if config.use_vault:
        repo_entries.append("""        <repository>
            <id>jitpack.io</id>
            <url>https://jitpack.io</url>
        </repository>""")
    if config.use_placeholderapi:
        repo_entries.append("""        <repository>
            <id>placeholderapi</id>
            <url>https://repo.extendedclip.com/content/repositories/placeholderapi/</url>
        </repository>""")
    if config.use_luckperms:
        repo_entries.append("""        <repository>
            <id>luckperms</id>
            <url>https://repo.lucko.me/</url>
        </repository>""")

    repositories_block = "\n".join(repo_entries)

    dependency_entries = [f"""        <dependency>
            <groupId>{group_id}</groupId>
            <artifactId>{artifact_id}</artifactId>
            <version>{api_version}</version>
            <scope>provided</scope>
        </dependency>"""]

    if config.use_vault:
        dependency_entries.append("""        <dependency>
            <groupId>com.github.MilkBowl</groupId>
            <artifactId>VaultAPI</artifactId>
            <version>1.7</version>
            <scope>provided</scope>
        </dependency>""")
    if config.use_placeholderapi:
        dependency_entries.append("""        <dependency>
            <groupId>me.clip</groupId>
            <artifactId>placeholderapi</artifactId>
            <version>2.11.6</version>
            <scope>provided</scope>
        </dependency>""")
    if config.use_luckperms:
        dependency_entries.append("""        <dependency>
            <groupId>net.luckperms</groupId>
            <artifactId>api</artifactId>
            <version>5.4</version>
            <scope>provided</scope>
        </dependency>""")
    if config.use_adventure:
        dependency_entries.append("""        <dependency>
            <groupId>net.kyori</groupId>
            <artifactId>adventure-api</artifactId>
            <version>4.17.0</version>
            <scope>provided</scope>
        </dependency>
        <dependency>
            <groupId>net.kyori</groupId>
            <artifactId>adventure-text-minimessage</artifactId>
            <version>4.17.0</version>
            <scope>provided</scope>
        </dependency>""")

    dependencies_block = "\n".join(dependency_entries)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>{config.package_name}</groupId>
    <artifactId>{config.plugin_name.lower()}</artifactId>
    <version>{config.version}</version>
    <packaging>jar</packaging>

    <name>{config.plugin_name}</name>
    <description>{config.description}</description>

    <properties>
        <maven.compiler.source>{config.java_version}</maven.compiler.source>
        <maven.compiler.target>{config.java_version}</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

    <repositories>
{repositories_block}
    </repositories>

    <dependencies>
{dependencies_block}
    </dependencies>

    <build>
        <finalName>{config.plugin_name}</finalName>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.13.0</version>
            </plugin>
        </plugins>
    </build>
</project>
"""


def generate_gitignore() -> str:
    """Render a .gitignore suitable for both Gradle and Maven projects."""
    return """# IntelliJ IDEA
.idea/
*.iml
out/

# Gradle
.gradle/
build/

# Maven
target/

# OS
.DS_Store
Thumbs.db
"""
