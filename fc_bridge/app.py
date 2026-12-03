"""Native Windows/macOS profile editor. PS5 transport stays in chiaki-ng for v0.1."""

from pathlib import Path
import sys
from time import monotonic

from PySide6.QtCore import QEvent, QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QHeaderView,
    QLabel, QMainWindow, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

from . import __version__
from .chiaki import export_chiaki_profile
from .model import CONTROLS, KEYS, InputPreview, Profile


class StickView(QWidget):
    def __init__(self, title):
        super().__init__()
        self.title = title
        self.setObjectName("stick")
        self.axes = (0, 0)
        self.setMinimumSize(160, 160)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QPointF(self.width() / 2, self.height() / 2 - 8)
        radius = min(self.width(), self.height()) * .30
        painter.setPen(QPen(QColor("#42536a"), 1))
        painter.setBrush(QColor("#162233"))
        painter.drawEllipse(center, radius, radius)
        painter.drawLine(QPointF(center.x() - radius, center.y()), QPointF(center.x() + radius, center.y()))
        painter.drawLine(QPointF(center.x(), center.y() - radius), QPointF(center.x(), center.y() + radius))
        x, y = self.axes
        # Scale the display into the circle; this is a direction preview, not a
        # claim about chiaki-ng's analog normalization or network timing.
        length = max(1, (x*x + y*y) ** .5)
        painter.setBrush(QColor("#75edb1"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(center.x() + x/length*radius*.72,
                                   center.y() + y/length*radius*.72), 9, 9)
        painter.setPen(QColor("#b8c6d9"))
        painter.drawText(0, self.height()-30, self.width(), 25, Qt.AlignmentFlag.AlignCenter, self.title)


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.profile = Profile.default()
        self.preview = InputPreview(self.profile)
        self.testing = False
        self.dirty = False
        self.setWindowTitle(f"FC Keyboard Bridge · {__version__}")
        self.resize(1080, 790)
        self.setMinimumSize(860, 620)
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 22, 28, 20)
        layout.setSpacing(14)

        eyebrow = QLabel("FC KEYBOARD BRIDGE   /   FIRST PLAYABLE PROFILE")
        eyebrow.setObjectName("eyebrow")
        layout.addWidget(eyebrow)
        title = QLabel("Your keyboard. Your controls.")
        title.setObjectName("title")
        layout.addWidget(title)
        summary = QLabel("Prepare a keyboard layout for FC 27 on PS5. Test here, then play through chiaki-ng.")
        summary.setWordWrap(True)
        layout.addWidget(summary)

        toolbar = QHBoxLayout()
        self.presets = QComboBox()
        self.presets.addItems(["Arrow keys + WASD actions", "WASD + J/K/U/I actions"])
        self.presets.setAccessibleName("Starting keyboard layout")
        self.presets.currentIndexChanged.connect(self.change_preset)
        toolbar.addWidget(self.presets)
        toolbar.addStretch()
        for text, handler in (("Open profile", self.load_profile), ("Save profile", self.save_profile)):
            button = QPushButton(text)
            button.clicked.connect(handler)
            toolbar.addWidget(button)
        layout.addLayout(toolbar)

        body = QHBoxLayout()
        self.table = QTableWidget(len(CONTROLS), 3)
        self.table.setHorizontalHeaderLabels(["Controller input", "FC action hint", "Your key"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.combos = {}
        for row, control in enumerate(CONTROLS):
            self.table.setItem(row, 0, QTableWidgetItem(control.label))
            self.table.setItem(row, 1, QTableWidgetItem(control.hint))
            combo = QComboBox()
            combo.addItems(KEYS)
            combo.setCurrentText(self.profile.bindings[control.id])
            combo.setAccessibleName(f"Keyboard key for {control.label}")
            combo.currentTextChanged.connect(lambda key, cid=control.id: self.assign(cid, key))
            self.table.setCellWidget(row, 2, combo)
            self.table.setRowHeight(row, 38)
            self.combos[control.id] = combo
        body.addWidget(self.table, 3)

        panel = QFrame()
        panel.setObjectName("panel")
        panel.setMinimumWidth(280)
        right = QVBoxLayout(panel)
        right.setContentsMargins(18, 16, 18, 16)
        self.mode_label = QLabel("LOCAL INPUT PREVIEW")
        self.mode_label.setObjectName("eyebrow")
        right.addWidget(self.mode_label)
        self.left_stick = StickView("Movement / left stick")
        self.right_stick = StickView("Skills / right stick")
        sticks = QHBoxLayout()
        sticks.setSpacing(0)
        self.left_stick.setMinimumSize(120, 150)
        self.right_stick.setMinimumSize(120, 150)
        sticks.addWidget(self.left_stick)
        sticks.addWidget(self.right_stick)
        right.addLayout(sticks)
        self.active_label = QLabel("Press Start key test to try your layout.")
        self.active_label.setWordWrap(True)
        self.active_label.setMinimumHeight(80)
        self.active_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        right.addWidget(self.active_label)
        self.test_button = QPushButton("Start key test")
        self.test_button.setObjectName("primary")
        self.test_button.clicked.connect(self.toggle_test)
        right.addWidget(self.test_button)
        note = QLabel("Esc stops the test. Switching apps releases all preview inputs.\n\nThis preview does not send inputs to your PS5.")
        note.setWordWrap(True)
        right.addWidget(note)
        right.addStretch()
        export = QPushButton("Prepare chiaki-ng profile…")
        export.clicked.connect(self.export_profile)
        right.addWidget(export)
        help_button = QPushButton("Setup and first match guide")
        help_button.clicked.connect(self.show_guide)
        right.addWidget(help_button)
        body.addWidget(panel, 2)
        layout.addLayout(body, 1)

        self.status = QLabel("Arrow layout ready · keyboard only in v0.1 · no PS5 connection in this app")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        hint = QLabel("Action hints assume FC's Classic controller preset. Your in-game settings decide each action.")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_preview)
        self.timer.start(40)
        QApplication.instance().installEventFilter(self)

    def confirm_discard(self):
        return not self.dirty or QMessageBox.question(
            self, "Unsaved profile", "Discard unsaved layout changes?",
            QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel) == QMessageBox.StandardButton.Discard

    def replace_profile(self, profile):
        self.stop_test()
        self.profile = profile
        self.preview = InputPreview(profile)
        self.dirty = False
        for control, combo in self.combos.items():
            combo.blockSignals(True)
            combo.setCurrentText(profile.bindings[control])
            combo.blockSignals(False)
        self.status.setText(f"{profile.name} · ready to test")

    def change_preset(self, index):
        if not self.confirm_discard():
            self.presets.blockSignals(True)
            self.presets.setCurrentIndex(1-index)
            self.presets.blockSignals(False)
            return
        self.replace_profile(Profile.wasd() if index else Profile.default())

    def assign(self, control, key):
        try:
            self.profile.assign(control, key)
            self.dirty = True
            self.status.setText("Layout changed · save your profile to keep it")
        except ValueError as exc:
            combo = self.combos[control]
            combo.blockSignals(True)
            combo.setCurrentText(self.profile.bindings[control])
            combo.blockSignals(False)
            self.status.setText(str(exc))

    def toggle_test(self):
        if self.testing:
            self.stop_test()
        else:
            self.testing = True
            self.preview.clear()
            self.test_button.setText("Stop key test (Esc)")
            self.table.setEnabled(False)
            self.presets.setEnabled(False)
            self.setFocus()
            self.status.setText("Testing locally · hold movement + sprint + pass together · Esc stops")

    def stop_test(self):
        self.testing = False
        self.preview.clear()
        self.table.setEnabled(True)
        self.presets.setEnabled(True)
        self.test_button.setText("Start key test")
        self.refresh_preview()

    def eventFilter(self, obj, event):
        if self.testing:
            if event.type() == QEvent.Type.ApplicationDeactivate:
                self.stop_test()
                self.status.setText("Test stopped because the app lost focus. All preview inputs released.")
            elif event.type() in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
                if event.key() == Qt.Key.Key_Escape:
                    self.stop_test()
                    return True
                if event.isAutoRepeat():
                    return True
                key = QKeySequence(event.key()).toString(QKeySequence.SequenceFormat.PortableText)
                if event.type() == QEvent.Type.KeyRelease:
                    self.preview.release(key)
                elif not event.modifiers() & (Qt.KeyboardModifier.ControlModifier |
                                               Qt.KeyboardModifier.AltModifier |
                                               Qt.KeyboardModifier.MetaModifier):
                    self.preview.press(key)
                return True
        return super().eventFilter(obj, event)

    def refresh_preview(self):
        for view, name in ((self.left_stick, "left"), (self.right_stick, "right")):
            view.axes = self.preview.axes(name)
            view.update()
        active = self.preview.active()
        if active:
            labels = [c.label for c in CONTROLS if c.id in active]
            duration = monotonic() - min(self.preview.held.values())
            self.active_label.setText(" + ".join(labels) + f"\nLongest hold: {duration:.2f}s")
        else:
            self.active_label.setText("Listening… press your mapped keys." if self.testing else "Press Start key test to try your layout.")

    def save_profile(self):
        self.stop_test()
        filename, _ = QFileDialog.getSaveFileName(self, "Save keyboard profile", "fc27-profile.json", "Keyboard profile (*.json)")
        if filename:
            try:
                self.profile.save(Path(filename))
                self.dirty = False
                self.status.setText("Profile saved. This JSON contains key bindings only.")
            except (ValueError, OSError) as exc:
                QMessageBox.warning(self, "Cannot save profile", str(exc))

    def load_profile(self):
        self.stop_test()
        if not self.confirm_discard():
            return
        filename, _ = QFileDialog.getOpenFileName(self, "Open keyboard profile", "", "Keyboard profile (*.json)")
        if filename:
            try:
                self.replace_profile(Profile.load(Path(filename)))
            except (ValueError, OSError, UnicodeError) as exc:
                QMessageBox.warning(self, "Cannot open profile", str(exc))

    def export_profile(self):
        self.stop_test()
        QMessageBox.information(self, "Prepare a separate chiaki-ng profile",
            "First register and test your PS5 in chiaki-ng. Set chiaki-ng to English, then use its Export Settings.\n\n"
            "Select that exported INI next. We copy it, replace the keyboard mappings, and name the new profile FC Keyboard Bridge. "
            "Your original file stays intact.\n\nThe resulting INI contains console credentials. Keep both INI files private.")
        source, _ = QFileDialog.getOpenFileName(self, "Select original chiaki-ng settings export", "", "chiaki-ng settings (*.ini)")
        if not source:
            return
        destination, _ = QFileDialog.getSaveFileName(self, "Save a NEW chiaki-ng settings file", "fc-keyboard-bridge.ini", "chiaki-ng settings (*.ini)")
        if destination:
            try:
                export_chiaki_profile(Path(source), Path(destination), self.profile)
                self.status.setText("Prepared. Import the new INI in chiaki-ng, select FC Keyboard Bridge, then restart its stream.")
                QMessageBox.information(self, "Profile prepared",
                    "In chiaki-ng, import the new INI and select FC Keyboard Bridge. Restart the stream and keep its window focused while playing.\n\n"
                    "Your original named profile remains available. If FC Keyboard Bridge already existed, importing replaces that profile.\n\n"
                    "First test in FC's offline Practice Arena. PS5 gameplay has not yet been verified with this tool.")
            except (ValueError, OSError) as exc:
                QMessageBox.warning(self, "Cannot prepare profile", str(exc))

    def show_guide(self):
        self.stop_test()
        QMessageBox.information(self, "First match checklist",
            "1. Install chiaki-ng from github.com/chiaki-ng/chiaki-ng/releases.\n"
            "2. Enable Remote Play on PS5; connect PC/Mac and PS5 to the same network.\n"
            "3. Register the PS5 in chiaki-ng and test a normal stream.\n"
            "4. Pick and test your keyboard layout in this app. Save its JSON.\n"
            "5. Set chiaki-ng to English. Export its settings, then click Prepare chiaki-ng profile here.\n"
            "6. Import the new INI in chiaki-ng and select FC Keyboard Bridge.\n"
            "7. Restart the stream; keep chiaki-ng focused while playing. You may watch the PS5's HDMI screen.\n"
            "8. Use FC's Classic controller preset in the offline Practice Arena first.\n\n"
            "Full guide: docs/QUICKSTART.md in the project.\n"
            "v0.1 supports keyboard profiles. Mouse control and a built-in PS5 connection come later.")

    def closeEvent(self, event):
        self.stop_test()
        if self.confirm_discard():
            QApplication.instance().removeEventFilter(self)
            event.accept()
        else:
            event.ignore()


STYLE = """
QWidget { background: #0e1724; color: #e2ebf7; font-size: 13px; }
QLabel#title { font-size: 30px; font-weight: 700; }
QLabel#eyebrow { color: #75edb1; font-size: 11px; font-weight: 700; }
QFrame#panel { background: #162233; border-radius: 12px; }
QFrame#panel QLabel, QWidget#stick { background: transparent; }
QPushButton { background: #24354b; border: 1px solid #42536a; border-radius: 6px; padding: 10px 12px; }
QPushButton:hover { background: #344c68; }
QPushButton:focus, QComboBox:focus { border: 2px solid #75edb1; }
QPushButton#primary { background: #75edb1; color: #10251d; font-weight: 700; }
QComboBox { background: #1c2b3f; border: 1px solid #42536a; border-radius: 4px; padding: 7px; min-width: 80px; }
QTableWidget { border: 1px solid #304159; gridline-color: #24354b; background: #111d2c; }
QHeaderView::section { background: #1c2b3f; color: #b8c6d9; padding: 10px; border: none; }
QTableWidget:disabled { color: #8190a5; }
QMessageBox QLabel { min-width: 420px; }
"""


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("FC Keyboard Bridge")
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = Window()
    window.show()
    sys.exit(app.exec())
