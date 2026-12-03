"""Create a separate named profile using Qt's own INI type handling."""

import os
from pathlib import Path
import shutil
import tempfile

from PySide6.QtCore import QSettings

from .model import Profile

CHIAKI_PROFILE = "FC Keyboard Bridge"


def export_chiaki_profile(source: Path, destination: Path, profile: Profile):
    """Never modify the original; only replace bindings in a copied export.

    Keep QByteArray values and other Qt-specific data intact by using QSettings.
    Source/destination are user-selected local files, never sent over the network.
    """
    profile.validate()
    if source.resolve() == destination.resolve():
        raise ValueError("Choose a different output file. Your original export is the backup.")
    if destination.exists() and os.path.samefile(source, destination):
        raise ValueError("Output points to your original export. Choose a different file.")
    if destination.exists():
        raise ValueError("Output already exists. Choose a new filename to keep backups intact.")
    if source.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Settings export is too large (maximum 8 MB).")
    settings = QSettings(str(source.resolve()), QSettings.Format.IniFormat)
    settings.setFallbacksEnabled(False)
    if settings.status() != QSettings.Status.NoError:
        raise ValueError("Cannot read this settings export.")
    if str(settings.value("version", "")) != "2":
        raise ValueError("Expected a chiaki-ng version-2 settings export. Export it from chiaki-ng first.")
    try:
        host_count = int(settings.value("registered_hosts/size", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid console registration section.") from exc
    if host_count < 1:
        raise ValueError("Register and test your PS5 in chiaki-ng before exporting settings.")
    if not settings.contains("settings/this_profile"):
        raise ValueError("Missing current profile. Use chiaki-ng's Export Settings first.")

    # Work beside the destination, so the final publication is atomic. Hard-link
    # publication fails if another process creates destination in the meantime.
    fd, temporary = tempfile.mkstemp(prefix=".fc-", suffix=".ini", dir=destination.parent)
    os.close(fd)
    temporary = Path(temporary)
    try:
        shutil.copyfile(source, temporary)
        output = QSettings(str(temporary), QSettings.Format.IniFormat)
        output.setFallbacksEnabled(False)
        output.remove("keymap")
        for control, key in profile.bindings.items():
            output.setValue("keymap/" + control, key)
        output.setValue("settings/this_profile", CHIAKI_PROFILE)
        output.setValue("settings/keyboard_enabled", True)
        output.setValue("settings/mouse_touch_enabled", False)
        output.sync()
        if output.status() != QSettings.Status.NoError:
            raise OSError("Could not write the new settings export.")
        del output
        os.link(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
