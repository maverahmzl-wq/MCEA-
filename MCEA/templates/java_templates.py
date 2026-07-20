"""
templates/java_templates.py
------------------------------
Generates every Java source file for the plugin: the main plugin
class, the manager classes, example command/listener implementations,
utility classes and the optional third-party API hooks.

Every function receives the ProjectConfig currently held by the UI and
returns the complete file content as a string.
"""

from core.config_model import ProjectConfig


def main_class(config: ProjectConfig) -> str:
    """Render the main plugin class (e.g. src/main/java/.../MyPlugin.java)."""

    imports = []
    fields = []
    init_lines = []
    getters = []

    if config.use_command_manager:
        imports.append(f"import {config.package_name}.commands.CommandManager;")
        fields.append("    private CommandManager commandManager;")
        init_lines.append("        this.commandManager = new CommandManager(this);")
        init_lines.append("        this.commandManager.registerCommands();")
        getters.append(
            "    public CommandManager getCommandManager() {\n"
            "        return commandManager;\n"
            "    }\n"
        )

    if config.use_listener_manager:
        imports.append(f"import {config.package_name}.listeners.ListenerManager;")
        fields.append("    private ListenerManager listenerManager;")
        init_lines.append("        this.listenerManager = new ListenerManager(this);")
        init_lines.append("        this.listenerManager.registerListeners();")
        getters.append(
            "    public ListenerManager getListenerManager() {\n"
            "        return listenerManager;\n"
            "    }\n"
        )

    if config.use_config_manager:
        imports.append(f"import {config.package_name}.managers.ConfigManager;")
        fields.append("    private ConfigManager configManager;")
        init_lines.append("        this.configManager = new ConfigManager(this);")
        init_lines.append("        this.configManager.loadConfig();")
        getters.append(
            "    public ConfigManager getConfigManager() {\n"
            "        return configManager;\n"
            "    }\n"
        )

    if config.use_file_manager:
        imports.append(f"import {config.package_name}.managers.FileManager;")
        fields.append("    private FileManager fileManager;")
        init_lines.append("        this.fileManager = new FileManager(this);")
        getters.append(
            "    public FileManager getFileManager() {\n"
            "        return fileManager;\n"
            "    }\n"
        )

    if config.use_message_manager:
        imports.append(f"import {config.package_name}.managers.MessageManager;")
        fields.append("    private MessageManager messageManager;")
        init_lines.append("        this.messageManager = new MessageManager(this);")
        init_lines.append("        this.messageManager.loadMessages();")
        getters.append(
            "    public MessageManager getMessageManager() {\n"
            "        return messageManager;\n"
            "    }\n"
        )

    if config.use_vault:
        imports.append(f"import {config.package_name}.api.VaultHook;")
        fields.append("    private VaultHook vaultHook;")
        init_lines.append("        this.vaultHook = new VaultHook(this);")
        init_lines.append("        this.vaultHook.setup();")
        getters.append(
            "    public VaultHook getVaultHook() {\n"
            "        return vaultHook;\n"
            "    }\n"
        )

    if config.use_placeholderapi:
        imports.append(f"import {config.package_name}.api.PlaceholderAPIHook;")
        fields.append("    private PlaceholderAPIHook placeholderAPIHook;")
        init_lines.append(
            "        if (getServer().getPluginManager().getPlugin(\"PlaceholderAPI\") != null) {"
        )
        init_lines.append("            this.placeholderAPIHook = new PlaceholderAPIHook(this);")
        init_lines.append("            this.placeholderAPIHook.register();")
        init_lines.append("        }")
        getters.append(
            "    public PlaceholderAPIHook getPlaceholderAPIHook() {\n"
            "        return placeholderAPIHook;\n"
            "    }\n"
        )

    if config.use_luckperms:
        imports.append(f"import {config.package_name}.api.LuckPermsHook;")
        fields.append("    private LuckPermsHook luckPermsHook;")
        init_lines.append("        this.luckPermsHook = new LuckPermsHook(this);")
        init_lines.append("        this.luckPermsHook.setup();")
        getters.append(
            "    public LuckPermsHook getLuckPermsHook() {\n"
            "        return luckPermsHook;\n"
            "    }\n"
        )

    if config.use_adventure:
        imports.append(f"import {config.package_name}.api.AdventureUtils;")
        fields.append("    private AdventureUtils adventureUtils;")
        init_lines.append("        this.adventureUtils = new AdventureUtils(this);")
        getters.append(
            "    public AdventureUtils getAdventureUtils() {\n"
            "        return adventureUtils;\n"
            "    }\n"
        )

    imports_block = "\n".join(imports)
    fields_block = "\n".join(fields)
    init_block = "\n".join(init_lines)
    getters_block = "\n".join(getters)

    return f"""package {config.package_name};

import org.bukkit.plugin.java.JavaPlugin;
{imports_block}

/**
 * Main plugin class for {config.plugin_name}.
 * Generated with MCEA (Minecraft Creator for Easy Addons).
 *
 * @author {config.author}
 */
public final class {config.main_class} extends JavaPlugin {{

    private static {config.main_class} instance;

{fields_block}

    @Override
    public void onEnable() {{
        instance = this;
        getLogger().info("{config.plugin_name} v{config.version} has been enabled.");

{init_block}
    }}

    @Override
    public void onDisable() {{
        getLogger().info("{config.plugin_name} has been disabled.");
    }}

    /**
     * @return the static instance of this plugin.
     */
    public static {config.main_class} getInstance() {{
        return instance;
    }}

{getters_block}
}}
"""


def command_manager(config: ProjectConfig) -> str:
    """Render the CommandManager class."""
    return f"""package {config.package_name}.commands;

import {config.package_name}.{config.main_class};

/**
 * Registers every command owned by the plugin.
 * Add new commands here as the project grows.
 */
public final class CommandManager {{

    private final {config.main_class} plugin;

    public CommandManager({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Registers all plugin commands with the server's command map.
     * Remember to also declare each command inside plugin.yml.
     */
    public void registerCommands() {{
        if (plugin.getCommand("{config.plugin_name.lower()}") != null) {{
            plugin.getCommand("{config.plugin_name.lower()}").setExecutor(new MainCommand(plugin));
        }}
    }}
}}
"""


def example_command(config: ProjectConfig) -> str:
    """Render an example command class implementing CommandExecutor."""
    return f"""package {config.package_name}.commands;

import {config.package_name}.{config.main_class};
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.ChatColor;

/**
 * Example command for {config.plugin_name}.
 * Usage: /{config.plugin_name.lower()}
 */
public final class MainCommand implements CommandExecutor {{

    private final {config.main_class} plugin;

    public MainCommand({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {{
        sender.sendMessage(ChatColor.GOLD + "{config.plugin_name}" + ChatColor.GRAY
                + " version " + ChatColor.WHITE + "{config.version}");
        sender.sendMessage(ChatColor.GRAY + "{config.description}");
        return true;
    }}
}}
"""


def listener_manager(config: ProjectConfig) -> str:
    """Render the ListenerManager class."""
    return f"""package {config.package_name}.listeners;

import {config.package_name}.{config.main_class};

/**
 * Registers every event listener owned by the plugin.
 * Add new listeners here as the project grows.
 */
public final class ListenerManager {{

    private final {config.main_class} plugin;

    public ListenerManager({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Registers all plugin listeners with the server's plugin manager.
     */
    public void registerListeners() {{
        plugin.getServer().getPluginManager().registerEvents(new PlayerJoinListener(plugin), plugin);
    }}
}}
"""


def example_listener(config: ProjectConfig) -> str:
    """Render an example PlayerJoinEvent listener."""
    return f"""package {config.package_name}.listeners;

import {config.package_name}.{config.main_class};
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;

/**
 * Example listener that greets players when they join the server.
 */
public final class PlayerJoinListener implements Listener {{

    private final {config.main_class} plugin;

    public PlayerJoinListener({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    @EventHandler
    public void onPlayerJoin(PlayerJoinEvent event) {{
        event.getPlayer().sendMessage("Welcome! {config.plugin_name} is active on this server.");
    }}
}}
"""


def config_manager(config: ProjectConfig) -> str:
    """Render the ConfigManager class, responsible for config.yml."""
    return f"""package {config.package_name}.managers;

import {config.package_name}.{config.main_class};
import org.bukkit.configuration.file.FileConfiguration;

/**
 * Loads and provides access to the plugin's config.yml file.
 */
public final class ConfigManager {{

    private final {config.main_class} plugin;
    private FileConfiguration config;

    public ConfigManager({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Saves the default config.yml (if missing) and loads it into memory.
     */
    public void loadConfig() {{
        plugin.saveDefaultConfig();
        plugin.reloadConfig();
        this.config = plugin.getConfig();
    }}

    /**
     * Reloads config.yml from disk.
     */
    public void reload() {{
        plugin.reloadConfig();
        this.config = plugin.getConfig();
    }}

    public FileConfiguration getConfig() {{
        return config;
    }}
}}
"""


def file_manager(config: ProjectConfig) -> str:
    """Render the FileManager class, responsible for arbitrary custom
    YAML/data files stored inside the plugin's data folder."""
    return f"""package {config.package_name}.managers;

import {config.package_name}.{config.main_class};
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.configuration.file.YamlConfiguration;

import java.io.File;
import java.io.IOException;

/**
 * Handles creation, loading and saving of custom data files that are
 * not covered by Bukkit's built-in getConfig()/saveDefaultConfig().
 */
public final class FileManager {{

    private final {config.main_class} plugin;

    public FileManager({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Returns (creating it if necessary) a YAML file located inside the
     * plugin's data folder.
     *
     * @param fileName file name, e.g. "data.yml"
     * @return the loaded YamlConfiguration
     */
    public FileConfiguration getOrCreateYaml(String fileName) {{
        File file = new File(plugin.getDataFolder(), fileName);
        if (!file.exists()) {{
            plugin.getDataFolder().mkdirs();
            try {{
                file.createNewFile();
            }} catch (IOException exception) {{
                plugin.getLogger().warning("Could not create file: " + fileName);
            }}
        }}
        return YamlConfiguration.loadConfiguration(file);
    }}

    /**
     * Saves a YamlConfiguration back to disk.
     */
    public void save(FileConfiguration configuration, String fileName) {{
        File file = new File(plugin.getDataFolder(), fileName);
        try {{
            configuration.save(file);
        }} catch (IOException exception) {{
            plugin.getLogger().warning("Could not save file: " + fileName);
        }}
    }}
}}
"""


def message_manager(config: ProjectConfig) -> str:
    """Render the MessageManager class, responsible for messages.yml."""
    return f"""package {config.package_name}.managers;

import {config.package_name}.{config.main_class};
import org.bukkit.ChatColor;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.configuration.file.YamlConfiguration;

import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

/**
 * Loads messages.yml and provides translated, color-coded messages.
 */
public final class MessageManager {{

    private final {config.main_class} plugin;
    private FileConfiguration messages;

    public MessageManager({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Copies the bundled messages.yml (if missing) and loads it.
     */
    public void loadMessages() {{
        File file = new File(plugin.getDataFolder(), "messages.yml");
        if (!file.exists()) {{
            plugin.getDataFolder().mkdirs();
            plugin.saveResource("messages.yml", false);
        }}
        this.messages = YamlConfiguration.loadConfiguration(file);
    }}

    /**
     * Returns a color-translated message for the given key, or the key
     * itself (in red) if it could not be found.
     */
    public String get(String key) {{
        if (messages == null) {{
            return ChatColor.RED + "Missing message: " + key;
        }}
        String raw = messages.getString(key, ChatColor.RED + "Missing message: " + key);
        return ChatColor.translateAlternateColorCodes('&', raw);
    }}
}}
"""


def util_class(config: ProjectConfig) -> str:
    """Render a small StringUtils helper class inside utils/."""
    return f"""package {config.package_name}.utils;

import org.bukkit.ChatColor;

/**
 * Small collection of static string helpers used across
 * {config.plugin_name}.
 */
public final class StringUtils {{

    private StringUtils() {{
        // Utility class: prevent instantiation.
    }}

    /**
     * Translates '&' color codes into Bukkit ChatColor codes.
     */
    public static String colorize(String input) {{
        if (input == null) {{
            return "";
        }}
        return ChatColor.translateAlternateColorCodes('&', input);
    }}

    /**
     * Capitalizes the first letter of a string, leaving the rest unchanged.
     */
    public static String capitalize(String input) {{
        if (input == null || input.isEmpty()) {{
            return input;
        }}
        return Character.toUpperCase(input.charAt(0)) + input.substring(1);
    }}
}}
"""


def storage_manager(config: ProjectConfig) -> str:
    """Render a StorageManager placeholder for future database/storage
    integrations (e.g. SQLite, MySQL, flat files)."""
    return f"""package {config.package_name}.storage;

import {config.package_name}.{config.main_class};

/**
 * Placeholder storage layer for {config.plugin_name}.
 * Extend this class to add SQLite, MySQL or flat-file persistence.
 */
public final class StorageManager {{

    private final {config.main_class} plugin;

    public StorageManager({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Called on plugin startup. Open database connections or load
     * data files here.
     */
    public void connect() {{
        plugin.getLogger().info("Storage layer ready (no backend configured yet).");
    }}

    /**
     * Called on plugin shutdown. Close database connections or flush
     * data files here.
     */
    public void disconnect() {{
        plugin.getLogger().info("Storage layer shut down.");
    }}
}}
"""


def vault_api(config: ProjectConfig) -> str:
    """Render the Vault economy/permissions hook."""
    return f"""package {config.package_name}.api;

import {config.package_name}.{config.main_class};
import net.milkbowl.vault.economy.Economy;
import net.milkbowl.vault.permission.Permission;
import org.bukkit.plugin.RegisteredServiceProvider;

/**
 * Hooks into Vault to provide economy and permission access.
 * Requires the Vault plugin and a compatible economy plugin to be
 * installed on the server.
 */
public final class VaultHook {{

    private final {config.main_class} plugin;
    private Economy economy;
    private Permission permission;

    public VaultHook({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Attempts to hook into Vault's economy and permission services.
     * Safe to call even if Vault is not installed.
     */
    public void setup() {{
        if (plugin.getServer().getPluginManager().getPlugin("Vault") == null) {{
            plugin.getLogger().warning("Vault not found. Economy/permission features disabled.");
            return;
        }}

        RegisteredServiceProvider<Economy> economyProvider =
                plugin.getServer().getServicesManager().getRegistration(Economy.class);
        if (economyProvider != null) {{
            this.economy = economyProvider.getProvider();
        }}

        RegisteredServiceProvider<Permission> permissionProvider =
                plugin.getServer().getServicesManager().getRegistration(Permission.class);
        if (permissionProvider != null) {{
            this.permission = permissionProvider.getProvider();
        }}
    }}

    public Economy getEconomy() {{
        return economy;
    }}

    public Permission getPermission() {{
        return permission;
    }}
}}
"""


def placeholder_api(config: ProjectConfig) -> str:
    """Render the PlaceholderAPI expansion hook."""
    return f"""package {config.package_name}.api;

import {config.package_name}.{config.main_class};
import me.clip.placeholderapi.expansion.PlaceholderExpansion;
import org.bukkit.entity.Player;
import org.jetbrains.annotations.NotNull;

/**
 * Registers custom placeholders for {config.plugin_name}.
 * Usage in any plugin that supports PlaceholderAPI:
 * percent-sign {config.plugin_name.lower()}_example percent-sign
 */
public final class PlaceholderAPIHook extends PlaceholderExpansion {{

    private final {config.main_class} plugin;

    public PlaceholderAPIHook({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Registers this expansion with PlaceholderAPI.
     */
    public void register() {{
        this.register_();
    }}

    private void register_() {{
        super.register();
    }}

    @Override
    public @NotNull String getIdentifier() {{
        return "{config.plugin_name.lower()}";
    }}

    @Override
    public @NotNull String getAuthor() {{
        return "{config.author}";
    }}

    @Override
    public @NotNull String getVersion() {{
        return "{config.version}";
    }}

    @Override
    public boolean persist() {{
        return true;
    }}

    @Override
    public String onPlaceholderRequest(Player player, @NotNull String params) {{
        if (player == null) {{
            return "";
        }}
        if (params.equalsIgnoreCase("example")) {{
            return "Hello, " + player.getName() + "!";
        }}
        return null;
    }}
}}
"""


def luckperms_api(config: ProjectConfig) -> str:
    """Render the LuckPerms API hook."""
    return f"""package {config.package_name}.api;

import {config.package_name}.{config.main_class};
import net.luckperms.api.LuckPerms;
import net.luckperms.api.LuckPermsProvider;

/**
 * Hooks into the LuckPerms API for permission group lookups.
 * Requires the LuckPerms plugin to be installed on the server.
 */
public final class LuckPermsHook {{

    private final {config.main_class} plugin;
    private LuckPerms luckPerms;

    public LuckPermsHook({config.main_class} plugin) {{
        this.plugin = plugin;
    }}

    /**
     * Attempts to obtain the LuckPerms API instance.
     * Safe to call even if LuckPerms is not installed.
     */
    public void setup() {{
        if (plugin.getServer().getPluginManager().getPlugin("LuckPerms") == null) {{
            plugin.getLogger().warning("LuckPerms not found. Group lookup features disabled.");
            return;
        }}
        try {{
            this.luckPerms = LuckPermsProvider.get();
        }} catch (IllegalStateException exception) {{
            plugin.getLogger().warning("Could not connect to the LuckPerms API.");
        }}
    }}

    public LuckPerms getLuckPerms() {{
        return luckPerms;
    }}
}}
"""


def adventure_utils(config: ProjectConfig) -> str:
    """Render an Adventure API helper class for modern text components."""
    return f"""package {config.package_name}.api;

import {config.package_name}.{config.main_class};
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.minimessage.MiniMessage;
import org.bukkit.command.CommandSender;

/**
 * Small helper around the Adventure API / MiniMessage for sending
 * modern, component-based chat messages.
 */
public final class AdventureUtils {{

    private final {config.main_class} plugin;
    private final MiniMessage miniMessage;

    public AdventureUtils({config.main_class} plugin) {{
        this.plugin = plugin;
        this.miniMessage = MiniMessage.miniMessage();
    }}

    /**
     * Converts a MiniMessage-formatted string into an Adventure Component.
     * Example input: "<gold>Hello <bold>world</bold>!</gold>"
     */
    public Component parse(String miniMessageText) {{
        return miniMessage.deserialize(miniMessageText);
    }}

    /**
     * Sends a MiniMessage-formatted message to any command sender.
     */
    public void send(CommandSender sender, String miniMessageText) {{
        sender.sendMessage(parse(miniMessageText));
    }}
}}
"""
