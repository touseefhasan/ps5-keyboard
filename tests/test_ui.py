import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import unittest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent, QKeySequence
from PySide6.QtWidgets import QApplication

from fc_bridge.app import STYLE, Window
from fc_bridge.model import KEYS

APP = QApplication.instance() or QApplication([])
APP.setStyle("Fusion")
APP.setStyleSheet(STYLE)


class UiTests(unittest.TestCase):
    def setUp(self):
        self.window = Window()
        self.window.show()
        APP.processEvents()

    def tearDown(self):
        self.window.dirty = False
        self.window.close()
        self.window.deleteLater()
        APP.processEvents()

    def send_key(self, event_type, key, repeat=False):
        event = QKeyEvent(event_type, key, Qt.KeyboardModifier.NoModifier, "", repeat)
        QApplication.sendEvent(self.window, event)

    def test_all_supported_keys_round_trip_through_qt(self):
        for key in KEYS:
            sequence = QKeySequence.fromString(key, QKeySequence.SequenceFormat.PortableText)
            self.assertEqual(sequence[0].key().name == "Key_unknown", False, key)
            self.assertEqual(QKeySequence(sequence[0].key()).toString(QKeySequence.SequenceFormat.PortableText), key)

    def test_key_test_tracks_press_release_and_escape(self):
        self.window.toggle_test()
        self.send_key(QEvent.Type.KeyPress, Qt.Key.Key_Up)
        self.send_key(QEvent.Type.KeyPress, Qt.Key.Key_D)
        self.assertEqual(self.window.preview.axes(), (0, -1))
        self.assertIn("moon", self.window.preview.active())
        self.send_key(QEvent.Type.KeyRelease, Qt.Key.Key_D)
        self.assertNotIn("moon", self.window.preview.active())
        self.send_key(QEvent.Type.KeyPress, Qt.Key.Key_Escape)
        self.assertFalse(self.window.testing)
        self.assertEqual(self.window.preview.active(), set())

    def test_focus_loss_releases_inputs_and_stops_test(self):
        self.window.toggle_test()
        self.send_key(QEvent.Type.KeyPress, Qt.Key.Key_D)
        self.window.eventFilter(APP, QEvent(QEvent.Type.ApplicationDeactivate))
        self.assertFalse(self.window.testing)
        self.assertEqual(self.window.preview.active(), set())

    def test_auto_repeat_release_does_not_drop_held_button(self):
        self.window.toggle_test()
        self.send_key(QEvent.Type.KeyPress, Qt.Key.Key_D)
        self.send_key(QEvent.Type.KeyRelease, Qt.Key.Key_D, repeat=True)
        self.assertIn("moon", self.window.preview.active())

    def test_conflicting_combo_is_restored(self):
        self.window.combos["cross"].setCurrentText("D")
        self.assertEqual(self.window.profile.bindings["cross"], "S")
        self.assertEqual(self.window.combos["cross"].currentText(), "S")

    def test_preset_switch_updates_editor_and_preview(self):
        self.window.presets.setCurrentIndex(1)
        self.assertEqual(self.window.combos["left_stick_up"].currentText(), "W")
        self.assertIs(self.window.preview.profile, self.window.profile)
