# -*- coding: utf-8 -*-
"""
Arrows Default Field Addon
Automatically fills the "Arrows" field with special symbols when adding new cards.
"""

from aqt import gui_hooks, mw
from aqt.addcards import AddCards
from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QPushButton, QFormLayout, QComboBox, QFont,
    Qt, QFrame, QWidget
)

# Special value for "All note types"
ALL_NOTE_TYPES = "__all__"

# Default configuration
DEFAULT_CONFIG = {
    "note_type": ALL_NOTE_TYPES,
    "field_name": "Arrows",
    "default_text": "→ ↑ ↓ ← α β γ • ⊕ ⊖ ° ≈ ≥ ➔ ± ⚠️ ☝🏻🧠"
}


def get_config():
    """Get addon configuration with defaults."""
    config = mw.addonManager.getConfig(__name__)
    if config is None:
        config = DEFAULT_CONFIG
    return config


def save_config(config):
    """Save addon configuration."""
    mw.addonManager.writeConfig(__name__, config)


def get_all_note_types():
    """Get all note type names."""
    return sorted([model["name"] for model in mw.col.models.all()])


def get_fields_for_note_type(note_type_name):
    """Get field names for a specific note type."""
    if note_type_name == ALL_NOTE_TYPES:
        field_names = set()
        for model in mw.col.models.all():
            for fld in model["flds"]:
                field_names.add(fld["name"])
        return sorted(field_names)
    else:
        model = mw.col.models.by_name(note_type_name)
        if model:
            return [fld["name"] for fld in model["flds"]]
        return []


class ConfigDialog(QDialog):
    """Custom configuration dialog."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Arrows Default Field")
        self.setFixedWidth(520)
        self.setup_ui()
        self.load_config()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(32, 28, 32, 24)

        # Form layout for dropdowns
        form = QFormLayout()
        form.setSpacing(12)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(16)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        # Note type
        self.note_type_combo = QComboBox()
        self.note_type_combo.addItem("All note types", ALL_NOTE_TYPES)
        for name in get_all_note_types():
            self.note_type_combo.addItem(name, name)
        self.note_type_combo.currentIndexChanged.connect(self.on_note_type_changed)
        form.addRow("Note type:", self.note_type_combo)

        # Field
        self.field_combo = QComboBox()
        form.addRow("Field:", self.field_combo)

        layout.addLayout(form)

        # Spacing
        layout.addSpacing(12)

        # Section header
        symbols_header = QLabel("Symbols")
        symbols_header.setStyleSheet("font-weight: bold;")
        layout.addWidget(symbols_header)

        layout.addSpacing(8)

        # Symbols text area
        self.symbols_edit = QTextEdit()
        self.symbols_edit.setMinimumHeight(80)
        self.symbols_edit.setMaximumHeight(80)
        font = QFont()
        font.setPointSize(15)
        self.symbols_edit.setFont(font)
        layout.addWidget(self.symbols_edit)

        layout.addSpacing(8)

        # Quick insert buttons
        quick_layout = QHBoxLayout()
        quick_layout.setSpacing(8)

        quick_symbols = [
            ("Arrows", "→ ↑ ↓ ← ➔"),
            ("Greek", "α β γ δ ε"),
            ("Math", "± ≈ ≥ ≤ ° ⊕ ⊖"),
            ("Misc", "• ⚠️ ☝🏻 🧠 ✓ ✗"),
        ]

        for name, symbols in quick_symbols:
            btn = QPushButton(name)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, s=symbols: self.insert_symbols(s))
            quick_layout.addWidget(btn)

        layout.addLayout(quick_layout)

        # Spacer
        layout.addStretch()

        # Bottom buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        reset_btn = QPushButton("Restore Defaults")
        reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_btn.clicked.connect(self.reset_to_defaults)
        btn_layout.addWidget(reset_btn)

        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setDefault(True)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self.save_and_close)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def on_note_type_changed(self):
        """Update field list when note type changes."""
        note_type = self.note_type_combo.currentData()
        self.field_combo.clear()
        self.field_combo.addItems(get_fields_for_note_type(note_type))

    def insert_symbols(self, symbols):
        """Insert symbols at cursor position."""
        cursor = self.symbols_edit.textCursor()
        cursor.insertText(symbols + " ")
        self.symbols_edit.setFocus()

    def load_config(self):
        """Load current configuration into the dialog."""
        config = get_config()

        note_type = config.get("note_type", DEFAULT_CONFIG["note_type"])
        index = self.note_type_combo.findData(note_type)
        if index >= 0:
            self.note_type_combo.setCurrentIndex(index)
        else:
            self.note_type_combo.setCurrentIndex(0)

        self.on_note_type_changed()
        field_name = config.get("field_name", DEFAULT_CONFIG["field_name"])
        index = self.field_combo.findText(field_name)
        if index >= 0:
            self.field_combo.setCurrentIndex(index)

        self.symbols_edit.setPlainText(config.get("default_text", DEFAULT_CONFIG["default_text"]))

    def reset_to_defaults(self):
        """Reset to default values."""
        self.note_type_combo.setCurrentIndex(0)
        self.on_note_type_changed()
        index = self.field_combo.findText(DEFAULT_CONFIG["field_name"])
        if index >= 0:
            self.field_combo.setCurrentIndex(index)
        self.symbols_edit.setPlainText(DEFAULT_CONFIG["default_text"])

    def save_and_close(self):
        """Save configuration and close dialog."""
        config = {
            "note_type": self.note_type_combo.currentData() or ALL_NOTE_TYPES,
            "field_name": self.field_combo.currentText().strip() or DEFAULT_CONFIG["field_name"],
            "default_text": self.symbols_edit.toPlainText().strip() or DEFAULT_CONFIG["default_text"]
        }
        save_config(config)
        self.accept()


def show_config_dialog():
    """Show the configuration dialog."""
    dialog = ConfigDialog(mw)
    dialog.exec()


def on_add_cards_did_init(add_cards: AddCards) -> None:
    """Called when the Add Cards window is initialized."""
    gui_hooks.editor_did_load_note.append(on_editor_did_load_note)


def on_editor_did_load_note(editor) -> None:
    """Called when a note is loaded into the editor."""
    if not editor.addMode:
        return

    note = editor.note
    if note is None:
        return

    config = get_config()
    note_type_config = config.get("note_type", ALL_NOTE_TYPES)
    field_name = config.get("field_name", DEFAULT_CONFIG["field_name"])
    default_text = config.get("default_text", DEFAULT_CONFIG["default_text"])

    current_note_type = note.note_type()["name"]
    if note_type_config != ALL_NOTE_TYPES and note_type_config != current_note_type:
        return

    field_names = [f["name"] for f in note.note_type()["flds"]]

    if field_name in field_names:
        field_index = field_names.index(field_name)
        if not note.fields[field_index].strip():
            note.fields[field_index] = default_text
            editor.loadNote()


# Register hooks
gui_hooks.add_cards_did_init.append(on_add_cards_did_init)

# Register custom config action
mw.addonManager.setConfigAction(__name__, show_config_dialog)
