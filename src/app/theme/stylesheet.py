"""Build application stylesheet from semantic tokens."""

from __future__ import annotations

from src.app.theme.tokens import FONT_FAMILY, RADII, SPACING, TYPE_SCALE, ThemeTokens


def build_stylesheet(t: ThemeTokens) -> str:
    return f"""
    * {{
        color: {t.text};
        font-family: {FONT_FAMILY};
        font-size: {TYPE_SCALE['body']}px;
    }}

    QMainWindow {{
        background: {t.bg};
        color: {t.text};
    }}

    QWidget {{ color: {t.text}; }}
    QLabel {{ background: transparent; }}

    #Sidebar {{
        background: {t.sidebar_bg};
        border-right: 1px solid {t.border};
    }}

    #SidebarBrandTitle {{
        color: {t.sidebar_text};
        font-weight: 700;
        font-size: {TYPE_SCALE['section_title']}px;
    }}

    #Sidebar QListWidget {{
        background: transparent;
        color: {t.sidebar_text};
        border: 0;
        outline: none;
    }}

    #Sidebar QListWidget::item {{
        padding: 11px 12px;
        margin: {SPACING['xs']}px {SPACING['sm']}px;
        border-radius: {RADII['md']}px;
        min-height: 24px;
    }}

    #Sidebar QListWidget::item:hover {{ background: {t.sidebar_active}; }}

    #Sidebar QListWidget::item:selected {{
        background: {t.sidebar_active};
    }}

    #PageTitle {{
        font-size: {TYPE_SCALE['page_title']}px;
        font-weight: 700;
        color: {t.text};
        background: transparent;
    }}

    #PageSubtitle {{
        font-size: {TYPE_SCALE['body']}px;
        color: {t.text_muted};
        background: transparent;
    }}

    #Card {{
        background: {t.surface};
        border: 1px solid {t.border};
        border-radius: {RADII['lg']}px;
    }}

    #SimulationCanvasCard {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: {RADII['lg']}px; }}
    #MetricTile {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: {RADII['md']}px; }}
    #MetricLabel {{ font-size: {TYPE_SCALE['caption']}px; font-weight: 500; color: {t.text_muted}; }}
    #MetricValue {{ font-size: 16px; font-weight: 600; color: {t.text}; }}
    #MetricIcon {{ background: transparent; }}
    #SimulationLegend {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: {RADII['md']}px; }}
    #LegendLabel {{ color: {t.text_muted}; font-size: {TYPE_SCALE['caption']}px; }}
    #SimulationFeedback {{ background: {t.surface_alt}; border: 1px solid {t.border}; border-radius: {RADII['md']}px; }}
    #SimulationFeedbackText {{ color: {t.text_muted}; }}
    #FeedbackDot {{ min-width: 8px; max-width: 8px; min-height: 8px; max-height: 8px;
        border-radius: 4px; background: {t.success}; }}
    #SimulationFeedback[state='idle'] #FeedbackDot {{ background: {t.text_muted}; }}
    #SimulationFeedback[state='running'] #FeedbackDot {{ background: {t.info}; }}
    #SimulationFeedback[state='paused'], #SimulationFeedback[state='stopping'] {{ border-color: {t.warning}; }}
    #SimulationFeedback[state='paused'] #FeedbackDot,
    #SimulationFeedback[state='stopping'] #FeedbackDot {{ background: {t.warning}; }}
    #SimulationFeedback[state='error'] {{ border-color: {t.danger}; }}
    #SimulationFeedback[state='error'] #FeedbackDot {{ background: {t.danger}; }}
    #PlaybackLabel {{ color: {t.text_muted}; font-weight: 600; }}
    #PlaybackSpeed {{ color: {t.text}; font-weight: 600; min-width: 28px; }}

    QPushButton {{
        background: {t.surface_alt};
        color: {t.text};
        border: 1px solid {t.border};
        border-radius: {RADII['sm']}px;
        padding: 9px 16px;
        min-height: 36px;
        font-weight: 500;
    }}

    QPushButton:hover {{
        background: {t.surface};
    }}

    QPushButton:pressed {{
        background: {t.surface_alt};
    }}

    QPushButton:disabled {{
        background: {t.surface_alt}; color: {t.text_muted}; border-color: {t.border};
    }}

    QPushButton[variant='primary'] {{
        background: {t.primary};
        color: {t.on_primary};
        border-color: {t.primary};
        font-weight: 600;
    }}

    QPushButton[variant='primary']:hover {{
        background: {t.primary_hover};
        border-color: {t.primary_hover};
    }}

    QPushButton[variant='primary']:pressed {{
        background: {t.primary_pressed};
        border-color: {t.primary_pressed};
    }}

    QPushButton[variant='danger'] {{
        background: {t.danger};
        color: {t.on_primary};
        border-color: {t.danger};
    }}

    QPushButton:disabled {{
        background: {t.surface_alt};
        color: {t.text_muted};
        border-color: {t.border};
    }}

    QPushButton:focus, QToolButton:focus, QLineEdit:focus,
    QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus,
    QListWidget:focus, QTableView:focus {{
        border: 2px solid {t.focus_ring};
        outline: none;
    }}

    QLabel[variant='muted'] {{
        color: {t.text_muted};
    }}

    #StatusDot {{ min-width: 8px; max-width: 8px; min-height: 8px; max-height: 8px;
        border-radius: 4px; background: {t.text_muted}; }}
    #StatusDot[state='running'], #StatusDot[state='complete'] {{ background: {t.success}; }}
    #StatusDot[state='paused'], #StatusDot[state='stopping'] {{ background: {t.warning}; }}
    #StatusDot[state='error'] {{ background: {t.danger}; }}

    QLabel[variant='section'] {{
        font-size: {TYPE_SCALE['section_title']}px;
        font-weight: 600;
    }}

    QLabel[variant='muted'] {{ color: {t.text_muted}; }}

    QGroupBox {{
        background: {t.surface}; border: 1px solid {t.border};
        border-radius: {RADII['md']}px; margin-top: 12px; padding: 12px;
        font-weight: 600;
    }}
    QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 5px; }}

    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTextEdit, QPlainTextEdit {{
        background: {t.surface};
        color: {t.text};
        border: 1px solid {t.border};
        border-radius: {RADII['sm']}px;
        padding: 6px 8px;
        selection-background-color: {t.primary};
        min-height: 28px;
    }}

    QComboBox QAbstractItemView,
    QListWidget,
    QTableView,
    QTreeView,
    QListView {{
        background: {t.surface};
        color: {t.text};
        border: 1px solid {t.border};
        alternate-background-color: {t.surface_alt};
    }}

    QHeaderView::section {{
        background: {t.surface_alt};
        color: {t.text};
        border: 0;
        border-right: 1px solid {t.border};
        border-bottom: 1px solid {t.border};
        padding: 6px;
        font-weight: 600;
    }}

    QTableView {{ gridline-color: {t.border}; selection-background-color: {t.sidebar_active}; }}
    QTableView::item {{ padding: 6px; }}

    QCheckBox, QRadioButton {{ spacing: 8px; }}
    QSlider::groove:horizontal {{ height: 5px; background: {t.border}; border-radius: 2px; }}
    QSlider::handle:horizontal {{ width: 16px; margin: -6px 0; border-radius: 8px; background: {t.primary}; }}

    QProgressBar {{
        background: {t.surface_alt};
        border: 1px solid {t.border};
        border-radius: {RADII['sm']}px;
        text-align: center;
        color: {t.text};
    }}

    QProgressBar::chunk {{
        background: {t.primary};
        border-radius: {RADII['sm']}px;
    }}

    #BatteryLevel[level='medium']::chunk {{ background: {t.warning}; }}
    #BatteryLevel[level='low']::chunk {{ background: {t.danger}; }}

    QTabBar::tab {{
        background: {t.surface_alt};
        border: 1px solid {t.border};
        border-bottom: 0;
        padding: 8px 12px;
        margin-right: 4px;
        border-top-left-radius: {RADII['sm']}px;
        border-top-right-radius: {RADII['sm']}px;
    }}

    QTabBar::tab:selected {{
        background: {t.surface};
    }}

    QStatusBar {{
        background: {t.surface};
        border-top: 1px solid {t.border};
    }}
    QStatusBar::item {{ border: 0; }}

    QToolTip {{
        background: {t.surface};
        color: {t.text};
        border: 1px solid {t.border};
        padding: 6px;
    }}

    QMenu {{
        background: {t.surface};
        color: {t.text};
        border: 1px solid {t.border};
    }}

    QMenu::item:selected {{
        background: {t.surface_alt};
    }}

    QScrollBar:vertical {{
        background: {t.surface_alt};
        width: 12px;
        margin: 0;
    }}

    QScrollBar::handle:vertical {{
        background: {t.border};
        border-radius: 6px;
        min-height: 24px;
    }}

    QScrollBar:horizontal {{
        background: {t.surface_alt};
        height: 12px;
        margin: 0;
    }}

    QScrollBar::handle:horizontal {{
        background: {t.border};
        border-radius: 6px;
        min-width: 24px;
    }}
    """
