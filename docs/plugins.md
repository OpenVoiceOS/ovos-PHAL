# Plugin sets
<!-- agent-hint
covers: the package extras of ovos-PHAL and the entry point name of each plugin
source: pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/configuration.md
-->

This page lists the plugins that each extra installs. It gives the name that you write in `mycroft.conf` for each one.

## Install a set

```bash
uv pip install --prerelease=allow "ovos_PHAL[linux,extras]"
```

`--prerelease=allow` lets uv install the prereleases of `ovos_PHAL` and of the plugins.

## The extras

| Extra | Package | Name in `mycroft.conf` | Groups | Function |
|---|---|---|---|---|
| `extras` | `ovos-phal-plugin-ipgeo` | `ovos-phal-plugin-ipgeo` | user | [Location from the IP address](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-ipgeo) |
| `extras` | `ovos-PHAL-plugin-connectivity-events` | `ovos-phal-plugin-connectivity-events` | user | [Connectivity change events](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events) |
| `extras` | `ovos-PHAL-plugin-oauth` | `ovos-PHAL-plugin-oauth` | user | [OAuth over the messagebus](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-oauth) |
| `linux` | `ovos-phal-plugin-alsa` | `ovos-PHAL-plugin-alsa` | user | [ALSA volume control](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) |
| `linux` | `ovos-phal-plugin-system` | `ovos-PHAL-plugin-system` | user, admin | [Reboot, shutdown and factory reset](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system) |
| `linux` | `ovos-PHAL-plugin-network-manager` | `ovos-PHAL-plugin-network-manager` | user, admin | [NetworkManager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager) |
| `linux` | `ovos-PHAL-plugin-wallpaper-manager` | `ovos-PHAL-plugin-wallpaper-manager` | user | [Wallpapers for homescreens](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-wallpaper-manager) |
| `mac` | `ovos-phal-plugin-mac` | see its repository | see its repository | [System functions of macOS](https://github.com/OscillateLabsLLC/ovos-phal-plugin-mac) |
| `mk1` | `ovos-PHAL-plugin-mk1` | `ovos-phal-mk1` | user, admin | [Mycroft Mark 1 hardware](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) |
| `mk2` | `ovos-PHAL-plugin-hotkeys` | `ovos-PHAL-plugin-hotkeys` | user | [Key presses to bus messages](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-hotkeys) |
| `mk2dev` | `ovos-PHAL-plugin-mk2-fan-control` | `ovos-PHAL-plugin-mk2-v6-fan-control` | user | [Fan control of the Mark 2 development kit](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk2-v6-fan-control) |

In the Groups column, "user" means `opm.phal` and "admin" means `opm.phal.admin`. The names and groups come from each plugin package, so its repository is the authority.

## Other plugins

A PHAL plugin outside these extras installs as a normal package. The service finds it through its entry point. The [manual page](https://openvoiceos.github.io/beta-technical-manual/phal/) lists more plugins.

## See the installed plugins

This command prints the names of the installed plugins of each group:

```bash
python -c "from ovos_plugin_manager.phal import find_phal_plugins, find_admin_plugins; print(list(find_phal_plugins())); print(list(find_admin_plugins()))"
```

Run it with the Python interpreter of the environment that runs PHAL.

---

[← Prev](configuration.md) · [Home](index.md) · [Next →](bus-messages.md)
