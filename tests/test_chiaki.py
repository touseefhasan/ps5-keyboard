from pathlib import Path
import tempfile
import unittest

from PySide6.QtCore import QByteArray, QSettings

from fc_bridge.chiaki import CHIAKI_PROFILE, export_chiaki_profile
from fc_bridge.model import Profile


class ChiakiExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "original.ini"
        self.output = Path(self.temp.name) / "fc.ini"
        settings = QSettings(str(self.source), QSettings.Format.IniFormat)
        settings.setValue("version", 2)
        settings.setValue("settings/this_profile", "Personal")
        settings.setValue("registered_hosts/size", 1)
        settings.setValue("registered_hosts/1/regist_key", QByteArray(b"test-only\x00\xff"))
        settings.setValue("settings/keyboard_enabled", False)
        settings.setValue("settings/resolution_local_ps5", "720p")
        settings.setValue("keymap/cross", "Return")
        settings.setValue("settings/psn_auth_token", "synthetic-test-token")
        settings.sync()

    def test_export_preserves_backup_credentials_and_unrelated_settings(self):
        original = self.source.read_bytes()
        export_chiaki_profile(self.source, self.output, Profile.default())
        self.assertEqual(self.source.read_bytes(), original)
        result = QSettings(str(self.output), QSettings.Format.IniFormat)
        self.assertEqual(result.value("settings/this_profile"), CHIAKI_PROFILE)
        self.assertEqual(result.value("keymap/cross"), "S")
        self.assertEqual(result.value("keymap/moon"), "D")
        self.assertEqual(result.value("keymap/left_stick_up"), "Up")
        self.assertEqual(result.value("registered_hosts/1/regist_key"), QByteArray(b"test-only\x00\xff"))
        self.assertEqual(result.value("settings/resolution_local_ps5"), "720p")
        self.assertEqual(result.value("settings/psn_auth_token"), "synthetic-test-token")
        self.assertTrue(result.value("settings/keyboard_enabled", type=bool))
        self.assertFalse(result.value("settings/mouse_touch_enabled", type=bool))
        self.assertEqual(len([k for k in result.allKeys() if k.startswith("keymap/")]), 26)

    def test_cannot_overwrite_source(self):
        with self.assertRaises(ValueError):
            export_chiaki_profile(self.source, self.source, Profile.default())

    def test_cannot_overwrite_existing_output(self):
        self.output.write_text("existing backup")
        with self.assertRaises(ValueError):
            export_chiaki_profile(self.source, self.output, Profile.default())
        self.assertEqual(self.output.read_text(), "existing backup")

    def test_rejects_settings_without_console_registration(self):
        settings = QSettings(str(self.source), QSettings.Format.IniFormat)
        settings.remove("registered_hosts")
        settings.sync()
        with self.assertRaises(ValueError):
            export_chiaki_profile(self.source, self.output, Profile.default())
        self.assertFalse(self.output.exists())

    def test_rejects_unknown_settings_version(self):
        settings = QSettings(str(self.source), QSettings.Format.IniFormat)
        settings.setValue("version", 3)
        settings.sync()
        with self.assertRaises(ValueError):
            export_chiaki_profile(self.source, self.output, Profile.default())

    def test_rejects_non_export_file(self):
        self.source.write_text("not a settings export")
        with self.assertRaises(ValueError):
            export_chiaki_profile(self.source, self.output, Profile.default())
