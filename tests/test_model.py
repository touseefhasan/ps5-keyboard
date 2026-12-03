import json
from pathlib import Path
import tempfile
import unittest

from fc_bridge.model import CONTROLS, InputPreview, Profile


class ProfileTests(unittest.TestCase):
    def test_both_presets_cover_all_controls_without_conflicts(self):
        for preset in (Profile.default(), Profile.wasd()):
            preset.validate()
            self.assertEqual(len(preset.bindings), 26)

    def test_duplicate_assignment_does_not_change_profile(self):
        profile = Profile.default()
        old = profile.bindings.copy()
        with self.assertRaises(ValueError):
            profile.assign("cross", "D")
        self.assertEqual(profile.bindings, old)

    def test_escape_reserved(self):
        with self.assertRaises(ValueError):
            Profile.default().assign("cross", "Esc")

    def test_save_load_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.json"
            Profile.wasd().save(path)
            self.assertEqual(Profile.load(path), Profile.wasd())

    def test_invalid_files_fail_cleanly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.json"
            for content in ("not json", "[]", '{"version":99}',
                            json.dumps({"version": 1, "name": "x", "bindings": {}})):
                path.write_text(content)
                with self.assertRaises(ValueError):
                    Profile.load(path)

    def test_oversized_file_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.json"
            path.write_text(" " * 65537)
            with self.assertRaises(ValueError):
                Profile.load(path)

    def test_changing_one_binding_keeps_other_controls(self):
        profile = Profile.default()
        profile.assign("cross", "7")
        self.assertEqual(profile.bindings["cross"], "7")
        self.assertEqual(profile.bindings["moon"], "D")


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.preview = InputPreview(Profile.default())

    def test_movement_sprint_and_shot_can_be_held_together(self):
        for key in ("Up", "Right", "E", "D"):
            self.preview.press(key)
        self.assertEqual(self.preview.axes(), (1, -1))
        self.assertIn("r2", self.preview.active())
        self.assertIn("moon", self.preview.active())
        self.preview.release("D")
        self.assertNotIn("moon", self.preview.active())
        self.assertIn("r2", self.preview.active())

    def test_opposing_directions_cancel_in_preview(self):
        self.preview.press("Left")
        self.preview.press("Right")
        self.assertEqual(self.preview.axes(), (0, 0))
        self.preview.release("Left")
        self.assertEqual(self.preview.axes(), (1, 0))

    def test_repeat_does_not_restart_hold_duration(self):
        self.preview.press("D")
        started = self.preview.held["D"]
        self.preview.press("D")
        self.assertEqual(self.preview.held["D"], started)

    def test_release_all_clears_sticks_and_buttons(self):
        for control in CONTROLS:
            self.preview.press(control.default)
        self.preview.clear()
        self.assertEqual(self.preview.active(), set())
        self.assertEqual(self.preview.axes(), (0, 0))
        self.assertEqual(self.preview.axes("right"), (0, 0))

    def test_unmapped_key_ignored(self):
        self.preview.press("Unknown")
        self.assertEqual(self.preview.held, {})
