"""Portable profiles and a local input preview; no console or account access."""

from dataclasses import dataclass
import json
from pathlib import Path
import string
from time import monotonic


@dataclass(frozen=True)
class Control:
    id: str
    label: str
    hint: str
    default: str


# IDs are chiaki-ng's English-language keymap names. Action labels are hints;
# FC's selected controller preset and possession decide the actual action.
CONTROLS = (
    Control("left_stick_up", "Left stick ↑", "Move up", "Up"),
    Control("left_stick_down", "Left stick ↓", "Move down", "Down"),
    Control("left_stick_left", "Left stick ←", "Move left", "Left"),
    Control("left_stick_right", "Left stick →", "Move right", "Right"),
    Control("cross", "Cross / ×", "Ground pass / contextual defence", "S"),
    Control("moon", "Circle / ○", "Shoot / contextual defence", "D"),
    Control("box", "Square / □", "Lob or cross / contextual defence", "A"),
    Control("pyramid", "Triangle / △", "Through ball / contextual defence", "W"),
    Control("r2", "R2", "Sprint", "E"),
    Control("l2", "L2", "Shield / jockey", "C"),
    Control("l1", "L1", "Modifier / player switching", "Q"),
    Control("r1", "R1", "Modifier / contextual action", "F"),
    Control("right_stick_up", "Right stick ↑", "Skill / contextual action", "I"),
    Control("right_stick_down", "Right stick ↓", "Skill / contextual action", "K"),
    Control("right_stick_left", "Right stick ←", "Skill / contextual action", "J"),
    Control("right_stick_right", "Right stick →", "Skill / contextual action", "L"),
    Control("d-pad_up", "D-pad ↑", "Tactics / navigation", "T"),
    Control("d-pad_down", "D-pad ↓", "Tactics / navigation", "G"),
    Control("d-pad_left", "D-pad ←", "Tactics / navigation", "H"),
    Control("d-pad_right", "D-pad →", "Tactics / navigation", "B"),
    Control("l3", "L3", "Left stick click", "X"),
    Control("r3", "R3", "Right stick click", "Z"),
    Control("options", "Options", "Pause / options", "Return"),
    Control("touchpad", "Touchpad", "Touchpad click", "Backspace"),
    Control("share", "Create", "Create menu", "F11"),
    Control("ps", "PS", "PS menu", "F12"),
)
CONTROL_IDS = {c.id for c in CONTROLS}
KEYS = tuple(string.ascii_uppercase + string.digits) + (
    "Up", "Down", "Left", "Right", "Space", "Return", "Backspace", "Tab",
) + tuple(f"F{i}" for i in range(1, 13))


@dataclass
class Profile:
    name: str
    bindings: dict[str, str]

    @classmethod
    def default(cls):
        return cls("FC 27 · Arrow keys", {c.id: c.default for c in CONTROLS})

    @classmethod
    def wasd(cls):
        profile = cls.default()
        profile.name = "FC 27 · WASD"
        profile.bindings.update({
            "left_stick_up": "W", "left_stick_down": "S",
            "left_stick_left": "A", "left_stick_right": "D",
            "cross": "J", "moon": "K", "box": "U", "pyramid": "I",
            "right_stick_up": "8", "right_stick_down": "5",
            "right_stick_left": "4", "right_stick_right": "6",
        })
        return profile

    def validate(self):
        if not isinstance(self.name, str) or not self.name.strip() or len(self.name) > 80:
            raise ValueError("Profile name must contain 1–80 characters.")
        if not isinstance(self.bindings, dict) or set(self.bindings) != CONTROL_IDS:
            raise ValueError("Profile must contain exactly the 26 supported controls.")
        used = set()
        for control in CONTROLS:
            key = self.bindings[control.id]
            if not isinstance(key, str) or key not in KEYS:
                raise ValueError(f"Unsupported key for {control.label}.")
            if key in used:
                raise ValueError(f"Key {key} is assigned more than once. Choose a different key.")
            used.add(key)

    def assign(self, control_id: str, key: str):
        """Reject conflicts atomically rather than silently reassigning a control."""
        if control_id not in CONTROL_IDS:
            raise ValueError("Unknown control.")
        candidate = Profile(self.name, {**self.bindings, control_id: key})
        candidate.validate()
        self.bindings = candidate.bindings

    def save(self, path: Path):
        self.validate()
        path.write_text(json.dumps({"version": 1, "name": self.name,
                                   "bindings": self.bindings}, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path):
        if path.stat().st_size > 64 * 1024:
            raise ValueError("Profile is too large (maximum 64 KB).")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
                raise ValueError("Unsupported profile format.")
            profile = cls(data.get("name"), data.get("bindings"))
            profile.validate()
            return profile
        except (TypeError, KeyError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid profile file.") from exc


class InputPreview:
    """Tracks held keys, without macros or repeated presses from OS auto-repeat."""

    def __init__(self, profile: Profile):
        profile.validate()
        self.profile = profile
        self.held: dict[str, float] = {}

    def press(self, key: str):
        if key in self.profile.bindings.values():
            self.held.setdefault(key, monotonic())

    def release(self, key: str):
        self.held.pop(key, None)

    def clear(self):
        self.held.clear()

    def active(self):
        return {control for control, key in self.profile.bindings.items() if key in self.held}

    def axes(self, stick="left"):
        active = self.active()
        prefix = f"{stick}_stick_"
        return (int(prefix + "right" in active) - int(prefix + "left" in active),
                int(prefix + "down" in active) - int(prefix + "up" in active))
