from threading import Thread

from ovos_plugin_manager.phal import find_phal_plugins
from ovos_config import Configuration
from ovos_utils.log import LOG
from ovos_bus_client.client import MessageBusClient
from ovos_utils.process_utils import ProcessStatus, StatusCallbackMap
from ovos_utils.skill_installer import ServiceInstaller


def on_ready():
    LOG.info('PHAL is ready.')


def on_stopping():
    LOG.info('PHAL is shutting down...')


def on_error(e='Unknown'):
    LOG.error(f'PHAL failed to launch ({e}).')


def on_alive():
    LOG.info('PHAL is alive')


def on_started():
    LOG.info('PHAL is started')


class PHAL:
    """
    Args:
        config (dict): PHAL config, usually from mycroft.conf
        bus (MessageBusClient): mycroft messagebus connection
        watchdog: (callable) function to call periodically indicating
                  operational status.
    """

    # seconds each plugin gets to shut down; the mk1 plugin waits 2 s for each
    # of its threads
    PLUGIN_SHUTDOWN_TIMEOUT = 10

    def __init__(self, config=None, bus=None,
                 on_ready=on_ready, on_error=on_error,
                 on_stopping=on_stopping, on_started=on_started, on_alive=on_alive,
                 watchdog=lambda: None, skill_id="PHAL", **kwargs):
        if not bus:
            bus = MessageBusClient()
            bus.run_in_thread()
        self.skill_id = skill_id
        self.bus = bus

        ready_hook = kwargs.get('ready_hook', on_ready)
        error_hook = kwargs.get('error_hook', on_error)
        stopping_hook = kwargs.get('stopping_hook', on_stopping)
        alive_hook = kwargs.get('alive_hook', on_alive)
        started_hook = kwargs.get('started_hook', on_started)
        callbacks = StatusCallbackMap(on_ready=ready_hook,
                                      on_error=error_hook,
                                      on_stopping=stopping_hook,
                                      on_alive=alive_hook,
                                      on_started=started_hook)
        self.status = ProcessStatus(skill_id, callback_map=callbacks)
        self._watchdog = watchdog  # TODO implement
        self.user_config = config or Configuration().get("PHAL") or {}
        if "admin" in self.user_config:
            self.admin_config = self.user_config.pop("admin")
        else:
            self.admin_config = {}
        self.drivers = {}
        self.status.bind(self.bus)
        # The admin PHAL is a *separate process* (usually root) that owns the
        # admin plugins, so it installs into its own environment under a
        # distinct topic. AdminPHAL passes skill_id="PHAL.admin"; the plain
        # PHAL daemon uses "PHAL". Route each to its own installer service so a
        # wifi/system (admin) plugin lands in the root env and a user plugin in
        # the user env.
        installer_service = "ovos_PHAL_admin" if self.skill_id == "PHAL.admin" \
            else "ovos_PHAL"
        self.installer = ServiceInstaller(self.bus, service_name=installer_service)

    def load_plugins(self):
        for name, plug in find_phal_plugins().items():
            # load the plugin only if not defined as admin plugin
            # (for plugins that can be used as admin or user plugins)
            if name in self.admin_config:
                LOG.debug(f"PHAL plugin {name} runs as admin plugin, skipping")
                continue

            config = self.user_config.get(name) or {}
            if config.get("enabled") is False:
                # Configuration explicitly disabled plugin
                LOG.debug(f"PHAL plugin {name} disabled in configuration")
                continue
            if hasattr(plug, "validator"):
                try:
                    enabled = plug.validator.validate(config)
                except Exception:
                    LOG.exception(f"Validator failed for PHAL plugin: {name}")
                    continue
            else:
                # Already checked if enabled == False, default to True
                enabled = True
            if enabled:
                try:
                    self.drivers[name] = plug(bus=self.bus, config=config)
                    LOG.info(f"PHAL plugin loaded: {name}")
                except Exception:
                    LOG.exception(f"failed to load PHAL plugin: {name}")
                    continue

    def start(self):
        self.status.set_started()
        try:
            self.load_plugins()
            self.status.set_ready()
        except Exception as e:
            LOG.exception(e)
            self.status.set_error(e)

    @staticmethod
    def _shutdown_plugin(name, plugin):
        try:
            plugin.shutdown()
        except Exception:
            LOG.exception(f"failed to shut down PHAL plugin: {name}")

    def shutdown(self):
        for name, plugin in self.drivers.items():
            # a daemon thread, so that a plugin that hangs cannot keep the
            # process alive
            thread = Thread(target=self._shutdown_plugin, args=(name, plugin),
                            daemon=True)
            thread.start()
            thread.join(self.PLUGIN_SHUTDOWN_TIMEOUT)
            if thread.is_alive():
                LOG.warning(f"PHAL plugin {name} did not shut down in "
                            f"{self.PLUGIN_SHUTDOWN_TIMEOUT} s, going on")
        if getattr(self, "installer", None):
            self.installer.shutdown()
        self.status.set_stopping()
