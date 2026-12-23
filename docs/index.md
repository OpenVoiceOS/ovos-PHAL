# ovos-PHAL documentation
<!-- agent-hint
covers: the reading order of the ovos-PHAL pages
source: ovos_PHAL/service.py, ovos_PHAL/admin.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

ovos-PHAL runs the hardware and system plugins of an OpenVoiceOS device. To install it, see the [README](../README.md).

```mermaid
flowchart LR
    user[ovos_PHAL] -->|loads| up[opm.phal plugins]
    admin[ovos_PHAL_admin] -->|loads| ap[opm.phal.admin plugins]
    up <--> bus((OVOS messagebus))
    ap <--> bus
```

| Page | What you get there |
|---|---|
| [Configuration](configuration.md) | The rules that decide which plugins load, and the keys that you set |
| [Plugin sets](plugins.md) | The packages in each extra and the name of each plugin |
| [Bus messages](bus-messages.md) | The messages that the service itself answers |
| [Python API](python.md) | The classes, their arguments and the contract for a plugin |
