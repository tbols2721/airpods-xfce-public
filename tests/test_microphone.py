"""Check saved music settings and recovery without desktop audio access."""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader(
    "airpods_tools", str(Path(__file__).resolve().parents[1] / "scripts/airpods-tools"))
spec = importlib.util.spec_from_loader(loader.name, loader)
tools = importlib.util.module_from_spec(spec)
loader.exec_module(tools)


class MicrophoneTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.state = Path(self.directory.name) / "airpods-xfce/microphone.json"
        self.path = "/org/bluez/hci0/dev_TEST"
        self.saved = {"path": self.path, "profile": "a2dp_sink", "codec": "sbc_xq_552",
                      "volume": [32123, 32123], "mute": False,
                      "default_sink": "music", "default_source": "music.monitor",
                      "routes": {"sink-inputs": [], "source-outputs": []}}
        self.defaults = {"sink": "calls", "source": "microphone"}
        self.card = {"active_profile": "handsfree_head_unit"}
        self.sink = {"name": "calls", "mute": False,
                     "volume": {"mono": {"value": 32123}}}
        self.source = {"name": "microphone", "mute": False,
                       "sample_specification": "s16le 1ch 16000Hz"}
        for active_patch in (
            patch.dict(os.environ, {"XDG_STATE_HOME": self.directory.name}),
            patch.object(tools, "airpods", return_value=("adapter", self.path, {"Connected": True})),
            patch.object(tools, "card_for", side_effect=lambda _: self.card),
            patch.object(tools, "playback_snapshot", return_value=self.saved),
            patch.object(tools, "select_profile"),
            patch.object(tools, "output_for", side_effect=lambda _, kind: self.sink if kind == "sinks" else self.source),
            patch.object(tools, "pulse", return_value=[]),
            patch.object(tools, "run", side_effect=self.run_audio),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            active_patch.__enter__()
            self.addCleanup(active_patch.__exit__, None, None, None)

    def run_audio(self, command, operation, *arguments):
        if operation.startswith("get-default-"):
            return self.defaults[operation.removeprefix("get-default-")]
        if operation.startswith("set-default-"):
            self.defaults[operation.removeprefix("set-default-")] = arguments[0]
        return ""

    def test_repeated_on_preserves_original_music_settings(self):
        tools.microphone("mic-on")
        original = self.state.read_bytes()
        with patch.object(tools, "playback_snapshot", side_effect=AssertionError("overwrote music settings")):
            tools.microphone("mic-on")
        self.assertEqual(self.state.read_bytes(), original)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.defaults, {"sink": "calls", "source": "microphone"})

    def test_failed_on_restores_music_and_removes_snapshot(self):
        with patch.object(tools, "select_profile", side_effect=RuntimeError("profile failed")), \
                patch.object(tools, "restore_playback") as restore:
            with self.assertRaisesRegex(RuntimeError, "profile failed"):
                tools.microphone("mic-on")
        restore.assert_called_once_with(self.path, self.saved)
        self.assertFalse(self.state.exists())

    def test_failed_automatic_recovery_keeps_snapshot_for_off(self):
        with patch.object(tools, "select_profile", side_effect=RuntimeError("profile failed")), \
                patch.object(tools, "restore_playback", side_effect=RuntimeError("disconnected")):
            with self.assertRaisesRegex(RuntimeError, "profile failed"):
                tools.microphone("mic-on")
        self.assertEqual(json.loads(self.state.read_text()), self.saved)

    def test_off_keeps_snapshot_until_restore_succeeds(self):
        tools.microphone("mic-on")
        with patch.object(tools, "restore_playback", side_effect=RuntimeError("device missing")):
            with self.assertRaisesRegex(RuntimeError, "device missing"):
                tools.microphone("mic-off")
        self.assertTrue(self.state.exists())
        with patch.object(tools, "restore_playback") as restore:
            tools.microphone("mic-off")
        restore.assert_called_once_with(self.path, self.saved)
        self.assertFalse(self.state.exists())

    def test_repeated_off_leaves_existing_stereo_settings_alone(self):
        self.card["active_profile"] = "a2dp_sink"
        with patch.object(tools, "restore_playback") as restore:
            tools.microphone("mic-off")
            tools.microphone("mic-off")
        restore.assert_not_called()

    def test_disconnected_device_does_not_save_settings_or_switch(self):
        with patch.object(tools, "airpods", return_value=("adapter", self.path, {"Connected": False})), \
                patch.object(tools, "select_profile") as select_profile:
            with self.assertRaisesRegex(RuntimeError, "Connect the AirPods first"):
                tools.microphone("mic-on")
        select_profile.assert_not_called()
        self.assertFalse(self.state.exists())


if __name__ == "__main__":
    unittest.main()
