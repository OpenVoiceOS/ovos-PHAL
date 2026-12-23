# Configuration
<!-- agent-hint
covers: the PHAL and PHAL.admin configuration sections and the plugin load rules
source: ovos_PHAL/service.py, ovos_PHAL/admin.py
generated: no
verify: python3 docs/check_examples.py
see: docs/plugins.md
-->

This page says which plugins each PHAL service loads. It also gives the keys that change that result.

## Example

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-alsa": {"enabled": true},
    "ovos-phal-plugin-ipgeo": {"enabled": false},
    "admin": {
      "ovos-PHAL-plugin-system": {"enabled": true}
    }
  }
}
```

The key of each block is the entry point name of the plugin. [Plugin sets](plugins.md) lists these names.

## Load rules of `ovos_PHAL`

The service looks at each installed plugin of the `opm.phal` group, in this order:

1. If `PHAL.admin` has a block for the plugin, the service skips it. The value of `enabled` in that block has no effect on this rule.
2. If `PHAL.<plugin>.enabled` is `false`, the service skips it.
3. If the plugin class has a `validator`, the service calls `validator.validate` with the plugin block. A `false` result skips the plugin. An error also skips it, and the service writes the error to the log.
4. The service makes the plugin object. If this fails, the service writes the error to the log and continues with the next plugin.

```mermaid
flowchart TD
    a[Installed opm.phal plugin] --> b{Block in PHAL.admin?}
    b -->|yes| skip[Skip]
    b -->|no| c{enabled is false?}
    c -->|yes| skip
    c -->|no| d{Validator accepts?}
    d -->|no| skip
    d -->|yes or no validator| load[Load]
```

With the validator of the base class, a plugin needs no block in the configuration to load.

The base class `PHALPlugin` of `ovos-plugin-manager` has a validator. It returns `true` when `enabled` is `true` or absent. A plugin can replace this validator, for example to look for its hardware.

## Load rules of `ovos_PHAL_admin`

The service looks at each installed plugin of the `opm.phal.admin` group, in this order:

1. If `PHAL` has a block for the plugin, the service skips it.
2. If `PHAL.admin.<plugin>.enabled` is absent or false, the service skips it.
3. If the plugin class has a `validator`, the service calls it. A rejection or an error skips the plugin.
4. The service makes the plugin object. An error goes to the log.

The base class `AdminPlugin` has the same validator as `PHALPlugin`. With this validator, only the value `true` loads the plugin.

## A plugin with a block in both sections

If a plugin has a block in `PHAL` and in `PHAL.admin`, neither service loads it. Keep the block of a plugin in one section.

Each service applies its rule to the configuration that its own process reads.

## The keys

| Key | Read by | Effect |
|---|---|---|
| `PHAL.<plugin>.enabled` | `ovos_PHAL` | `false` skips the plugin |
| `PHAL.admin.<plugin>.enabled` | `ovos_PHAL_admin` | A true value is necessary to load the plugin |
| Other keys in a plugin block | the service that loads it | The plugin gets the full block as its `config` argument |

## Where to put the configuration

An admin process that runs as root reads the user configuration of root, not of your user. Put the `PHAL.admin` section in the system configuration, `/etc/mycroft/mycroft.conf`. Both services read that file.

## When a change applies

A service reads the `PHAL` section and loads plugins when it starts. Restart the service after a change.

---

[Home](index.md) · [Next →](plugins.md)
