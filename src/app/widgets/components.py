"""Reusable desktop UI components for app pages."""

from __future__ import annotations

from typing import ClassVar

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.app.theme.map_palette import MAP_STATES


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", actions: list[QWidget] | None = None, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 16)
        top = QHBoxLayout()
        title_label = QLabel(title)
        title_label.setObjectName("PageTitle")
        top.addWidget(title_label)
        top.addStretch(1)
        for action in actions or []:
            top.addWidget(action)
        root.addLayout(top)
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("PageSubtitle")
            root.addWidget(subtitle_label)


class Card(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(16, 16, 16, 16)
        self.layout.setSpacing(10)


class SectionTitle(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setProperty("variant", "section")


class StatusChip(QFrame):
    STATE_LABELS: ClassVar[dict[str, str]] = {
        "idle": "Idle",
        "running": "Running",
        "paused": "Paused",
        "stopped": "Stopped",
        "error": "Error",
        "complete": "Complete",
    }

    def __init__(self, state: str = "idle", parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        row = QHBoxLayout(self)
        row.setContentsMargins(10, 4, 10, 4)
        row.setSpacing(8)
        self.dot = QLabel()
        self.dot.setObjectName("StatusDot")
        self.label = QLabel("")
        row.addWidget(self.dot)
        row.addWidget(self.label)
        self.set_state(state)

    def set_state(self, state: str) -> None:
        label = self.STATE_LABELS.get(state, state.title())
        self.label.setText(label)
        self.setProperty("state", state)
        self.dot.setProperty("state", state)
        self.style().unpolish(self)
        self.style().polish(self)
        self.dot.style().unpolish(self.dot)
        self.dot.style().polish(self.dot)


class MetricTile(Card):
    def __init__(self, label: str, value: str = chr(0x2014), unit: str = "", icon: QIcon | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("MetricTile")
        self.setMinimumHeight(64)
        self.layout.setContentsMargins(9, 7, 9, 7)
        self.layout.setSpacing(3)
        heading = QHBoxLayout()
        heading.setSpacing(7)
        self.icon_label = QLabel()
        self.icon_label.setObjectName("MetricIcon")
        if icon is not None:
            self.icon_label.setPixmap(icon.pixmap(16, 16))
        heading.addWidget(self.icon_label)
        self.name = QLabel(label)
        self.name.setObjectName("MetricLabel")
        self.name.setProperty("variant", "muted")
        self.name.setWordWrap(False)
        heading.addWidget(self.name, 1)
        self.layout.addLayout(heading)
        self.value = QLabel(value)
        self.value.setObjectName("MetricValue")
        self.value.setWordWrap(True)
        self.value.setMinimumHeight(24)
        self.unit = QLabel(unit)
        self.unit.setProperty("variant", "muted")
        self.layout.addWidget(self.value)
        if unit:
            self.layout.addWidget(self.unit)

    def set_value(self, value: str) -> None:
        self.value.setText(value)


class MapLegend(QFrame):
    """Compact map key using the same semantic colors as the renderer."""

    ITEMS = (
        ("wall", "Wall"), ("free", "Free space"), ("unknown", "Unknown"),
        ("door", "Door"), ("explored", "Explored"), ("frontier", "Frontier"),
        ("route", "Route"), ("cleaned", "Cleaned"), ("robot", "Robot"),
        ("start", "Start position"),
    )

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SimulationLegend")
        grid = QGridLayout(self)
        grid.setContentsMargins(10, 8, 10, 8)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)
        for index, (key, label) in enumerate(self.ITEMS):
            item = QWidget()
            row = QHBoxLayout(item)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(6)
            swatch = QLabel()
            swatch.setObjectName("LegendSwatch")
            swatch.setFixedSize(10, 10)
            color = MAP_STATES[key]["color"]
            radius = "5px" if key in {"explored", "cleaned", "robot", "start"} else "2px"
            if key == "route":
                swatch.setFixedSize(14, 3)
                radius = "1px"
            swatch.setStyleSheet(f"background-color: {color}; border-radius: {radius};")
            text = QLabel(label)
            text.setObjectName("LegendLabel")
            row.addWidget(swatch)
            row.addWidget(text)
            grid.addWidget(item, index // 5, index % 5)


class EmptyState(Card):
    def __init__(self, message: str, action_text: str | None = None, parent=None):
        super().__init__(parent)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text = QLabel(message)
        text.setWordWrap(True)
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text.setProperty("variant", "muted")
        self.layout.addWidget(text)
        self.action = None
        if action_text:
            self.action = QPushButton(action_text)
            self.action.setProperty("variant", "primary")
            self.layout.addWidget(self.action)


class Banner(QFrame):
    def __init__(self, kind: str = "info", text: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        row = QHBoxLayout(self)
        row.setContentsMargins(10, 8, 10, 8)
        self.label = QLabel(text)
        row.addWidget(self.label)
        self.set_kind(kind)

    def set_kind(self, kind: str) -> None:
        self.setProperty("kind", kind)
        self.style().unpolish(self)
        self.style().polish(self)

    def set_text(self, text: str) -> None:
        self.label.setText(text)
