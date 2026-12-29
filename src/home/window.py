from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QStackedWidget
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QIcon, QFont
from paths import IMAGES_DIR, ICONS_DIR
from pomodoro.pomodoro import Pomodoro
from check_list.check_list import Checklist
from metrics_hours.metrics_hours import MetricsHours
from metrics_subjects.metrics_subjects import MetricsSubjects
from like.like import Like

class HomeWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.drag_offset = None

        self.configure_window()
        self.setup_background()
        self.closed = self.configure_buttons_window("window-close.svg", 445, self.close)
        self.minimize = self.configure_buttons_window("window-minimize.svg", 420, self.showMinimized)

        self.setup_pages()
        self.setup_page_title()
        self.page_close_button = QPushButton(self)
        self.page_close_button.setGeometry(438, 93, 28, 28)
        self.page_close_button.setFlat(True)
        self.page_close_button.setStyleSheet("""
            QPushButton, QPushButton:hover, QPushButton:pressed {
                background: transparent;
                border: none;
            }
        """)
        self.page_close_button.setToolTip("Fechar aplicativo")
        self.page_close_button.setAccessibleName("Fechar aplicativo")
        self.page_close_button.clicked.connect(self.close)
        self.next_page_button = QPushButton(self)
        self.next_page_button.setGeometry(22, 94, 30, 30)
        self.next_page_button.setFlat(True)
        self.next_page_button.setStyleSheet("""
            QPushButton, QPushButton:hover, QPushButton:pressed {
                background: transparent;
                border: none;
            }
        """)
        self.next_page_button.setToolTip("Página anterior")
        self.next_page_button.setAccessibleName("Página anterior")
        self.next_page_button.clicked.connect(self.next_page)
        self.forward_page_button = QPushButton(self)
        self.forward_page_button.setGeometry(64, 96, 28, 28)
        self.forward_page_button.setFlat(True)
        self.forward_page_button.setStyleSheet("""
            QPushButton, QPushButton:hover, QPushButton:pressed {
                background: transparent;
                border: none;
            }
        """)
        self.forward_page_button.setToolTip("Próxima página")
        self.forward_page_button.setAccessibleName("Próxima página")
        self.forward_page_button.clicked.connect(self.forward_page)

    def forward_page(self):
        count = self.pages.count()
        if count:
            self.pages.setCurrentIndex((self.pages.currentIndex() + 1) % count)

    def next_page(self):
        count = self.pages.count()
        if count:
            self.pages.setCurrentIndex((self.pages.currentIndex() - 1) % count)

    def setup_page_title(self):
        self.page_titles = {
            self.pomodoro_page: "Pomodoro",
            self.check_list_page: "Checklist",
            self.metrics_hours_page: "Horas estudadas",
            self.metrics_subjects_page: "Matérias estudadas",
            self.like_page: "Favoritos",
        }
        self.page_title = QLabel(self)
        self.page_title.move(134, 85)
        self.page_title.setTextFormat(Qt.TextFormat.RichText)
        font = QFont(self.pomodoro_page.font_family)
        font.setPixelSize(18)
        font.setBold(True)
        self.page_title.setFont(font)
        self.page_title.setStyleSheet("background: transparent;")
        self.page_title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.pages.currentChanged.connect(self.update_page_title)
        self.update_page_title()

    def update_page_title(self, index=None):
        title = self.page_titles.get(self.pages.currentWidget(), "")
        self.page_title.setText(self.pomodoro_page.colorize_text(title))
        self.page_title.setAccessibleName(title)
        self.page_title.adjustSize()
        self.setWindowTitle(title)

    def configure_window(self):
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setWindowTitle("Teste")
        self.setFixedSize(478, 385)

    def setup_background(self):
        pixmap = QPixmap(str(IMAGES_DIR / "background.png"))

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.background = QLabel(self)
        self.background.setPixmap(
            pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def configure_buttons_window(self, icon_button, position_button, action):
        button = QPushButton(self)
        button.setIcon(QIcon(str(ICONS_DIR / icon_button)))
        button.setIconSize(QSize(28, 28))
        button.setFixedSize(QSize(28, 28))
        button.move(position_button, 1)

        button.setStyleSheet("""
            QPushButton {
                            background: transparent;
                            border: none;
                        }
        """)

        button.clicked.connect(action)

    def mousePressEvent(self, event):
        # position = event.position()

        # print(f"X: {position.x()}, Y: {position.y()}")
        if (
            event.button() == Qt.MouseButton.LeftButton and event.position().y() <= 100
        ):
            self.drag_offset = (
            event.globalPosition().toPoint() - self.pos()
        )

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(
            event.globalPosition().toPoint() - self.drag_offset
        )
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_offset = None

    def setup_pages(self):
        self.pages = QStackedWidget(self)
        self.pages.setGeometry(9.0, 120.0, 460, 245)

        self.pomodoro_page = Pomodoro()
        self.pages.addWidget(self.pomodoro_page)
        self.configure_button_pages("nav-tomato.svg", 27, self.pomodoro_page)

        self.check_list_page = Checklist()
        self.pages.addWidget(self.check_list_page)
        self.configure_button_pages("nav-check.svg", 109, self.check_list_page)

        self.metrics_hours_page = MetricsHours()
        self.pages.addWidget(self.metrics_hours_page)
        self.configure_button_pages("nav-bars.svg", 189, self.metrics_hours_page)

        self.metrics_subjects_page = MetricsSubjects()
        self.metrics_hours_page.records_changed.connect(self.metrics_subjects_page.set_records)
        self.metrics_subjects_page.set_records(self.metrics_hours_page.records)
        self.pages.addWidget(self.metrics_subjects_page)
        self.configure_button_pages("nav-pie.svg", 269, self.metrics_subjects_page)

        self.like_page = Like()
        self.pages.addWidget(self.like_page)
        self.configure_button_pages("nav-heart.svg", 352, self.like_page)

    def configure_button_pages(self, icon_button, position_button, page):
        page_button = QPushButton(self)
        page_button.setIcon(QIcon(str(ICONS_DIR / icon_button)))
        page_button.setIconSize(QSize(40, 40))
        page_button.setFixedSize(QSize(40, 40))
        page_button.move(position_button, 30)

        page_button.setStyleSheet("""
            QPushButton {
                            background: transparent;
                            border: none;
                        }
        """)


        page_button.clicked.connect(
            lambda: self.pages.setCurrentWidget(page)
        )
