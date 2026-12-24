import unittest
from threading import Event, Timer
from time import monotonic
from unittest.mock import patch, Mock

from ovos_utils.fakebus import FakeBus

_MOCK_CONFIG = {
    "admin": {
        "mock_admin_plugin": {},
        "mock_admin_enabled": {
            "enabled": True
        },
        "mock_admin_disabled": {
            "enabled": False
        }
    },
    "mock_enabled_plugin": {
        "enabled": True
    },
    "mock_disabled_plugin": {
        "enabled": False
    },
    "mock_plugin": {}
}


class MockPlugin:
    def __init__(self, *args, **kwargs):
        pass


class TestService(unittest.TestCase):
    def setUp(self):
        from ovos_PHAL.service import PHAL
        bus = FakeBus()
        self.service = PHAL(_MOCK_CONFIG, bus)

    @patch("ovos_PHAL.service.find_phal_plugins")
    def test_load_plugins(self, find_plugins):
        mock_plugins = {"mock_admin_plugin": Mock(),
                        "mock_admin_enabled": Mock(),
                        "mock_admin_disabled": Mock(),
                        "mock_disabled_plugin": Mock(),
                        "mock_plugin": MockPlugin,
                        "mock_enabled_plugin": Mock()}

        find_plugins.return_value = mock_plugins

        # Test without validators
        self.service.load_plugins()
        self.assertEqual(set(self.service.drivers.keys()),
                         {"mock_plugin", "mock_enabled_plugin"})
        self.service.drivers = {}

        # Tests with passing validators
        mock_plugins["mock_plugin"] = Mock()
        mock_plugins["mock_plugin"].validator.validate = Mock(return_value=True)
        mock_plugins["mock_enabled_plugin"].validator.validate = Mock(return_value=True)
        mock_plugins["mock_disabled_plugin"].validator.validate = Mock(return_value=True)
        self.service.load_plugins()
        self.assertEqual(set(self.service.drivers.keys()),
                         {"mock_plugin", "mock_enabled_plugin"})
        self.service.drivers = {}

        # Tests with failing validators
        mock_plugins["mock_plugin"].validator.validate.return_value = False
        mock_plugins["mock_enabled_plugin"].validator.validate.return_value = False
        mock_plugins["mock_disabled_plugin"].validator.validate.return_value = False
        self.service.load_plugins()
        self.assertEqual(self.service.drivers, {})

class TestShutdown(unittest.TestCase):
    def check(self, cls):
        service = cls(_MOCK_CONFIG, FakeBus())
        broken, working = Mock(), Mock()
        broken.shutdown.side_effect = RuntimeError
        service.drivers = {"broken": broken, "working": working}
        service.shutdown()
        broken.shutdown.assert_called_once_with()
        working.shutdown.assert_called_once_with()

    def test_plugins_are_shut_down(self):
        from ovos_PHAL.service import PHAL
        self.check(PHAL)

    def test_a_plugin_that_hangs_holds_neither_the_others_nor_the_stop(self):
        from ovos_PHAL.service import PHAL
        service = PHAL(_MOCK_CONFIG, FakeBus())
        release = Event()
        # ends the wait if the service has no limit, so the test fails in place
        # of hanging
        timer = Timer(5, release.set)
        timer.start()
        self.addCleanup(timer.cancel)
        self.addCleanup(release.set)
        hanging, working = Mock(), Mock()
        hanging.shutdown.side_effect = release.wait
        service.drivers = {"hanging": hanging, "working": working}
        with patch.object(PHAL, "PLUGIN_SHUTDOWN_TIMEOUT", 0.2, create=True), \
                patch("ovos_PHAL.service.LOG.warning") as warning:
            start = monotonic()
            service.shutdown()
            elapsed = monotonic() - start
        self.assertLess(elapsed, 3)
        working.shutdown.assert_called_once_with()
        self.assertIn("hanging", warning.call_args.args[0])

    def test_admin_plugins_are_shut_down(self):
        from ovos_PHAL.admin import AdminPHAL
        self.check(AdminPHAL)

