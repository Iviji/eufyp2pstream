import importlib.util
import pathlib
import sys
import types
import unittest
from unittest import mock


MODULE_PATH = pathlib.Path(__file__).parents[1] / "files" / "eufyp2pstream.py"
sys.path.insert(0, str(MODULE_PATH.parent))
sys.modules.setdefault("aiohttp", types.ModuleType("aiohttp"))
websocket_stub = types.ModuleType("websocket")
websocket_stub.EufySecurityWebSocket = object
sys.modules["websocket"] = websocket_stub
SPEC = importlib.util.spec_from_file_location("eufyp2pstream", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class ConnectorSelectionTests(unittest.TestCase):
    def test_single_device_is_selected_automatically(self):
        self.assertEqual(MODULE.Connector.select_device_serial(["doorbell"], ""), "doorbell")

    def test_multiple_devices_require_explicit_selection(self):
        self.assertIsNone(MODULE.Connector.select_device_serial(["doorbell", "camera"], ""))

    def test_configured_device_is_selected(self):
        devices = [{"serialNumber": "doorbell"}, {"serialNumber": "camera"}]
        self.assertEqual(MODULE.Connector.select_device_serial(devices, "doorbell"), "doorbell")

    def test_unknown_configured_device_is_rejected(self):
        self.assertIsNone(MODULE.Connector.select_device_serial(["doorbell"], "camera"))


class PrewarmEventTests(unittest.TestCase):
    def test_supported_positive_events_prewarm(self):
        for event in ("motion detected", "person detected", "rings"):
            with self.subTest(event=event):
                message = {"event": event, "serialNumber": "doorbell", "state": True}
                self.assertTrue(MODULE.Connector.is_prewarm_event(message, "doorbell"))

    def test_false_or_foreign_events_do_not_prewarm(self):
        cases = (
            {"event": "motion detected", "serialNumber": "doorbell", "state": False},
            {"event": "sound detected", "serialNumber": "doorbell", "state": True},
            {"event": "rings", "serialNumber": "other", "state": True},
        )
        for message in cases:
            with self.subTest(message=message):
                self.assertFalse(MODULE.Connector.is_prewarm_event(message, "doorbell"))


class ClientCleanupTests(unittest.TestCase):
    def test_last_disconnected_video_client_stops_after_grace(self):
        class ConnectorStub:
            def __init__(self):
                self.stop_calls = 0

            def schedule_stop_livestream(self):
                self.stop_calls += 1

        class DeadClient:
            def __init__(self):
                self.queue = object()

            def is_alive(self):
                return False

        connector = ConnectorStub()
        accept_thread = MODULE.ClientAcceptThread(None, None, "Video", connector, "doorbell")
        dead_client = DeadClient()
        accept_thread.my_threads = [dead_client]
        accept_thread.queues = [dead_client.queue]

        with mock.patch.object(MODULE.time, "time", return_value=100.0):
            accept_thread.update_threads()
        self.assertEqual(connector.stop_calls, 0)

        with mock.patch.object(MODULE.time, "time", return_value=116.0):
            accept_thread.update_threads()
        self.assertEqual(connector.stop_calls, 1)


if __name__ == "__main__":
    unittest.main()
