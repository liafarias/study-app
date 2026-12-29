import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from home.window import HomeWindow
from theme import apply_theme
from paths import ICONS_DIR

if sys.platform == "win32":
    import ctypes

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("StudyApp.Desktop")

app = QApplication(sys.argv)
app.setWindowIcon(QIcon(str(ICONS_DIR / "app-icon.png")))
apply_theme(app)

window = HomeWindow()
window.show()

app.exec()
