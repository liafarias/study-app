from PySide6.QtGui import QFont, QFontDatabase

from paths import FONTS_DIR


def apply_theme(app):
    font_id = QFontDatabase.addApplicationFont(str(FONTS_DIR / "DynaPuff-Regular.ttf"))
    if font_id == -1:
        raise RuntimeError("Não foi possível carregar a fonte DynaPuff")
    family = QFontDatabase.applicationFontFamilies(font_id)[0]
    font = QFont(family)
    font.setPixelSize(13)
    font.setWeight(QFont.Weight.Normal)
    app.setFont(font)
    app.setStyleSheet(f"""
        QWidget {{
            font-family: "{family}";
            color: white;
        }}
        QDialog, QMessageBox, QMenu, QToolTip {{
            background-color: #b96b83;
            color: white;
        }}
        QLineEdit, QSpinBox, QDoubleSpinBox, QDateTimeEdit, QComboBox {{
            background-color: #9f526a;
            color: white;
            selection-background-color: #d889a0;
            selection-color: white;
        }}
        QComboBox QAbstractItemView, QCalendarWidget QAbstractItemView {{
            background-color: #9f526a;
            color: white;
            selection-background-color: #d889a0;
            selection-color: white;
        }}
        QDialog QPushButton {{
            background-color: #9f526a;
            color: white;
            border: 1px solid white;
            border-radius: 4px;
            padding: 5px 10px;
        }}
    """)
