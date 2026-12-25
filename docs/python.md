# Python API
<!-- agent-hint
covers: the PHAL and AdminPHAL classes, their arguments and the plugin contract
source: ovos_PHAL/service.py, ovos_PHAL/admin.py, ovos_PHAL/detection.py
generated: no
verify: python3 docs/check_examples.py
see: docs/configuration.md
-->

This page is for programs that run a PHAL service themselves, and for authors of PHAL plugins.

## Run a service

```python
from ovos_PHAL import AdminPHAL
from ovos_utils import wait_for_exit_signal

admin = AdminPHAL(config={"ovos-PHAL-plugin-system": {"enabled": True}})
admin.start()
wait_for_exit_signal()
admin.shutdown()
```

## Constructor arguments

`PHAL` and `AdminPHAL` take the same arguments. Some defaults are different.

| Argument | Default in `PHAL` | Default in `AdminPHAL` | Effect |
|---|---|---|---|
| `config` | `None` | `None` | The configuration to use in place of `mycroft.conf` |
| `bus` | `None` | `None` | The messagebus client. Without one, the service makes and starts a `MessageBusClient` |
| `on_ready` | `on_ready` | `on_admin_ready` | Called when the service is ready |
| `on_error` | `on_error` | `on_admin_error` | Called with the error when `start` fails |
| `on_stopping` | `on_stopping` | `on_admin_stopping` | Called by `shutdown` |
| `on_started` | `on_started` | `on_admin_started` | Called when `start` begins |
| `on_alive` | `on_alive` | `on_admin_alive` | The service does not call it |
| `watchdog` | `lambda: None` | `lambda: None` | The service does not call it |
| `skill_id` | `"PHAL"` | `"PHAL.admin"` | The name in the status queries. `"PHAL.admin"` also selects the installer name `ovos_PHAL_admin` |

The keyword arguments `ready_hook`, `error_hook`, `stopping_hook`, `alive_hook` and `started_hook` replace the matching `on_` argument.

For `PHAL`, `config` is the content of the `PHAL` section, not the full `mycroft.conf`. An empty value makes the service read `mycroft.conf`. `PHAL` removes the `admin` key from the dictionary that you give it.

`AdminPHAL` accepts the `PHAL` section with its `admin` key. It also accepts a dictionary of admin plugin blocks without that key.

## Methods

| Method | What it does |
|---|---|
| `start()` | Loads the plugins, then reports ready. If `load_plugins` raises an error, it reports that error |
| `load_plugins()` | Loads the plugins by the [load rules](configuration.md) |
| `shutdown()` | Stops the installer and reports stopping. It does not call `shutdown` on the plugins |

The `drivers` attribute maps each plugin name to its plugin object.

## Write a plugin

A plugin package registers a class in the `opm.phal` or `opm.phal.admin` entry point group. The entry point name is the key in `mycroft.conf`.

```toml
[project.entry-points."opm.phal"]
"ovos-PHAL-plugin-example" = "ovos_phal_plugin_example:ExamplePlugin"
```

The service makes the object with two keyword arguments, `bus` and `config`. The base classes are in `ovos_plugin_manager.templates.phal`. Use `PHALPlugin` for a user plugin and `AdminPlugin` for an admin plugin.

```python
from ovos_plugin_manager.templates.phal import PHALPlugin


class ExamplePlugin(PHALPlugin):
    def __init__(self, bus=None, config=None):
        super().__init__(bus=bus, name="ovos-PHAL-plugin-example", config=config)

    def on_speak(self, message=None):
        self.log.info("a speak message arrived")
```

The base class connects `on_speak` and its other `on_` methods to their bus messages. To add a hardware check, set the `validator` class attribute to a class with a static `validate(config)` method that returns a `bool`.

## Hardware detection functions

The module `ovos_PHAL.detection` contains deprecated I2C probes. The services do not use them. Use [ovos-i2c-detection](https://pypi.org/project/ovos-i2c-detection/) in place of them.

---

[← Prev](bus-messages.md) · [Home](index.md)
