# Bus messages
<!-- agent-hint
covers: the status queries and package install requests that the PHAL services answer
source: ovos_PHAL/service.py, ovos_PHAL/admin.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

This page lists the messages that the PHAL services answer. Each plugin has its own messages, which its repository describes.

## The two services

| Command | Process name | Installer name |
|---|---|---|
| `ovos_PHAL` | `PHAL` | `ovos_PHAL` |
| `ovos_PHAL_admin` | `PHAL.admin` | `ovos_PHAL_admin` |

## Status queries

| Query | Meaning of `status: true` |
|---|---|
| `mycroft.PHAL.is_alive` | The user service is ready |
| `mycroft.PHAL.is_ready` | The user service is ready |
| `mycroft.PHAL.all_loaded` | The same as `is_ready` |
| `mycroft.PHAL.admin.is_alive` | The admin service is ready |
| `mycroft.PHAL.admin.is_ready` | The admin service is ready |
| `mycroft.PHAL.admin.all_loaded` | The same as `is_ready` |

The reply has the query type with `.response` at the end, and the data `{"status": true}` or `{"status": false}`.

A service is ready after it tries each plugin. A plugin that fails to load does not stop this. `ProcessStatus` of `ovos-utils` handles these queries.

## Package installs

Each service runs a `ServiceInstaller` of `ovos-utils`. It installs or removes Python packages for that service. The function is off by default.

| Request | Data | Services that act |
|---|---|---|
| `ovos.pip.install` | `{"packages": ["..."]}` | Each service on the bus that has an installer |
| `ovos.pip.install` | `{"packages": ["..."], "service_name": "ovos_PHAL"}` | The user service only |
| `ovos.pip.install.ovos_PHAL` | `{"packages": ["..."]}` | The user service only |

`ovos.pip.uninstall` has the same three forms. Use `ovos_PHAL_admin` to address the admin service.

The `service_name` key needs `ovos-utils` 0.15.0a1 or a later version. An earlier version ignores the key, so each installer acts. The topics with a service name at the end are deprecated in the versions that read `service_name`.

The reply is one of these messages:

| Reply | Data |
|---|---|
| `ovos.pip.install.complete` | none |
| `ovos.pip.install.failed` | `{"error": "..."}` |
| `ovos.pip.uninstall.complete` | none |
| `ovos.pip.uninstall.failed` | `{"error": "..."}` |

The `error` value is `pip disabled in mycroft.conf`, `no packages to install` or `error in pip subprocess`.

### Installer settings

`ovos-utils` reads these keys from the `skills.installer` section of `mycroft.conf`. The source of the keys, the topics and the error values is [`ovos_utils/skill_installer.py`](https://github.com/OpenVoiceOS/ovos-utils/blob/dev/ovos_utils/skill_installer.py):

| Key | Default | Effect |
|---|---|---|
| `allow_pip` | not set | `true` turns the installer on |
| `constraints` | the `constraints-stable.txt` file of `ovos-releases` | A file or URL that limits the versions. An install fails if it is not available |
| `allow_alphas` | `false` | `true` adds `--pre` to an install |
| `break_system_packages` | `false` | `true` adds `--break-system-packages` |

The installer uses `uv pip` if `uv` is on the `PATH`, and `pip` if it is not. An uninstall fails for a package that the constraints file lists.

Set `allow_pip` to `true` only if you trust each client of your messagebus. This is important for the admin service, which can run as root.

---

[← Prev](plugins.md) · [Home](index.md) · [Next →](python.md)
