"""Temas nativos Qt. O QSS é aplicado aos widgets; não há navegador embutido."""
THEMES = {
    "interativa": dict(bg="#11151d", sidebar="#161d28", surface="#19212d", raised="#202b3a", border="#303d4d",
                      text="#e7edf5", muted="#a6b5c9", accent="#548cfa", accent2="#25477a", select="#263f67",
                      danger="#f19b9b", green="#80d6aa", gold="#e8c576", radius=8, font=13)
}


def stylesheet(c):
    return f"""
    QWidget {{ color:{c['text']}; font-family:'Segoe UI','Inter','DejaVu Sans'; font-size:{c['font']}px; }}
    QMainWindow, QWidget#root {{ background:{c['bg']}; }}
    QFrame#panel, QWidget#panel {{ background:{c['surface']}; border:1px solid {c['border']}; border-radius:{c['radius']}px; }}
    QFrame#rail, QWidget#rail {{ background:{c['sidebar']}; border:0; }}
    QFrame#top {{ background:{c['sidebar']}; border-bottom:1px solid {c['border']}; }}
    QFrame#bar {{ background:{c['raised']}; border:1px solid {c['border']}; border-radius:6px; }}
    QLabel {{ background:transparent; border:0; }}
    QLabel#title {{font-size:27px;font-weight:700;}}
    QLabel#subtitle {{color:{c['muted']};font-size:13px;}}
    QLabel#heading {{font-size:18px;font-weight:700;}}
    QLabel#small {{color:{c['muted']};font-size:12px;}}
    QLabel#eyebrow {{color:{c['muted']};font-size:11px;font-weight:600;}}
    QLabel#metric {{font-size:28px;font-weight:700;}}
    QLabel#accent {{color:{c['accent']};font-weight:700;}}
    QPushButton, QToolButton {{background:{c['raised']}; border:1px solid {c['border']}; border-radius:6px; padding:7px 11px; font-weight:600;}}
    QPushButton:hover, QToolButton:hover {{border-color:{c['accent']};background:{c['select']};}}
    QPushButton:pressed,QToolButton:pressed {{background:{c['accent2']};}}
    QPushButton:disabled, QToolButton:disabled {{color:{c['muted']};background:{c['surface']};border-color:{c['surface']};}}
    QPushButton[role="primary"] {{background:{c['accent']};color:{'#101d1a' if c['accent']=='#79debd' else '#ffffff'};border:1px solid {c['accent']};}}
    QPushButton[role="primary"]:hover {{background:{c['accent2']};color:{c['text']};}}
    QPushButton[role="danger"] {{color:{c['danger']};background:{c['surface']};border-color:#70434a;}}
    QPushButton[role="nav"] {{text-align:left;padding:11px 13px;background:transparent;color:{c['muted']};border:1px solid transparent;border-radius:7px;}}
    QPushButton[role="nav"]:checked {{background:{c['select']};color:{c['text']};border-color:{c['accent2']};}}
    QPushButton[role="nav"]:hover {{background:{c['raised']};color:{c['text']};}}
    QPushButton[role="tag"] {{font-size:12px;padding:4px 8px;}}
    QLineEdit,QComboBox,QSpinBox,QDateEdit,QTextEdit,QPlainTextEdit {{background:{c['bg']};border:1px solid {c['border']};border-radius:6px;padding:7px;selection-background-color:{c['accent2']};selection-color:{c['text']};}}
    QLineEdit:focus,QComboBox:focus,QSpinBox:focus,QDateEdit:focus,QTextEdit:focus {{border-color:{c['accent']};}}
    QLineEdit[role="noteTitle"] {{border:1px solid transparent;background:transparent;font-weight:700;font-size:21px;padding:2px 0;}}
    QLineEdit[role="noteTitle"]:focus {{border-color:{c['border']};}}
    QComboBox QAbstractItemView {{background:{c['surface']};selection-background-color:{c['select']};border:1px solid {c['border']};}}
    QTreeWidget,QListWidget,QTableWidget {{background:{c['surface']};border:0;alternate-background-color:{c['raised']};selection-background-color:{c['select']};selection-color:{c['text']};outline:0;}}
    QTreeWidget::item,QListWidget::item {{padding:6px 3px;border-radius:4px;}}
    QTreeWidget::item:hover,QListWidget::item:hover {{background:{c['raised']};}}
    QTreeWidget::item:selected,QListWidget::item:selected {{background:{c['select']};color:{c['text']};}}
    QTableWidget::item {{padding:4px 7px;border-bottom:1px solid {c['border']};}}
    QHeaderView::section {{background:{c['raised']};color:{c['muted']};padding:9px 8px;border:0;border-bottom:1px solid {c['border']};font-weight:600;}}
    QScrollArea {{border:0;background:transparent;}}
    QScrollBar:vertical {{background:transparent;width:10px;margin:2px;}}
    QScrollBar::handle:vertical {{background:{c['border']};min-height:25px;border-radius:4px;}}
    QScrollBar:horizontal {{background:transparent;height:10px;margin:2px;}}
    QScrollBar::handle:horizontal {{background:{c['border']};min-width:25px;border-radius:4px;}}
    QScrollBar::add-line,QScrollBar::sub-line {{width:0;height:0;}}
    QScrollBar::add-page,QScrollBar::sub-page {{background:transparent;}}
    QProgressBar {{background:{c['raised']};border:0;border-radius:5px;min-height:8px;max-height:8px;text-align:center;}}
    QProgressBar::chunk {{background:{c['accent']};border-radius:5px;}}
    QMenu {{background:{c['surface']};border:1px solid {c['border']};padding:4px;}}
    QMenu::item {{padding:8px 16px;}} QMenu::item:selected {{background:{c['select']};}}
    QDialog,QMessageBox {{background:{c['bg']};}}
    QToolTip {{background:{c['raised']};color:{c['text']};border:1px solid {c['border']};}}
    QSplitter::handle {{background:{c['bg']};width:8px;}}
    QStatusBar {{background:{c['sidebar']};color:{c['muted']};font-size:12px;}}
    """
