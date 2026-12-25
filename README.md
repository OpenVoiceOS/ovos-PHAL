# ovos-PHAL
<!-- agent-hint
covers: what ovos-PHAL does, how to install it, its two commands and one example
source: ovos_PHAL/service.py, ovos_PHAL/admin.py, ovos_PHAL/__main__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

PHAL is the Platform/Hardware Abstraction Layer of [OpenVoiceOS](https://github.com/OpenVoiceOS). It is a service that loads PHAL plugins and connects each one to the OVOS messagebus. A plugin handles one piece of hardware or one system function, for example volume control or a button.

## Install

```bash
uv pip install --prerelease=allow ovos_PHAL
```

`--prerelease=allow` is necessary for package installs over the messagebus. Only prereleases of `ovos_PHAL` have that function.

The package contains no plugins. Install a plugin set with an extra:

```bash
uv pip install --prerelease=allow "ovos_PHAL[linux]"
```

The other extras are `extras`, `mac`, `mk1`, `mk2` and `mk2dev`. [Plugin sets](docs/plugins.md) lists the packages in each one.

## Run

| Command | Plugins it loads | Configuration section |
|---|---|---|
| `ovos_PHAL` | entry point group `opm.phal` | `PHAL` |
| `ovos_PHAL_admin` | entry point group `opm.phal.admin` | `PHAL.admin` |

The commands take no options. `ovos_PHAL_admin` is for plugins that need root rights.

## Configuration

`ovos_PHAL` loads each installed plugin, unless the configuration or the plugin rejects it. `ovos_PHAL_admin` loads a plugin only when you set `"enabled": true` for it.

```json
{
  "PHAL": {
    "ovos-phal-plugin-connectivity-events": {"enabled": false},
    "admin": {
      "ovos-PHAL-plugin-system": {"enabled": true}
    }
  }
}
```

This configuration disables one user plugin. It also moves the system plugin from `ovos_PHAL` to `ovos_PHAL_admin`.

| Key | Default | Effect |
|---|---|---|
| `PHAL.<plugin>.enabled` | not set | `false` stops `ovos_PHAL` from loading the plugin |
| `PHAL.<plugin>.<other key>` | not set | `ovos_PHAL` gives it to the plugin |
| `PHAL.admin.<plugin>` | not set | `ovos_PHAL` skips the plugin |
| `PHAL.admin.<plugin>.enabled` | not set | `true` lets `ovos_PHAL_admin` load the plugin |

[Configuration](docs/configuration.md) gives the full load rules.

## Example

This program runs the user service from Python until you stop it:

```python
from ovos_PHAL import PHAL
from ovos_utils import wait_for_exit_signal

phal = PHAL()
phal.start()
wait_for_exit_signal()
phal.shutdown()
```

## Documentation

| Page | What you get there |
|---|---|
| [Configuration](docs/configuration.md) | Which plugins each service loads |
| [Plugin sets](docs/plugins.md) | The extras, their packages and the plugin names |
| [Bus messages](docs/bus-messages.md) | Status queries and package installs over the messagebus |
| [Python API](docs/python.md) | The `PHAL` and `AdminPHAL` classes, and how to write a plugin |
| [OVOS technical manual: PHAL](https://openvoiceos.github.io/beta-technical-manual/phal/) | PHAL in the OVOS system |

## License

Apache-2.0. See [LICENSE](LICENSE).
