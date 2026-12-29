from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QHBoxLayout, QVBoxLayout, QApplication, QDialog,
    QDialogButtonBox, QFormLayout, QSpinBox
)
from PySide6.QtCore import Qt, QSize, QTimer, QVariantAnimation, QEasingCurve, QUrl
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtGui import (
    QPixmap, QIcon, QFont, QFontDatabase, QColor, QFontMetricsF,
    QPainter, QPainterPath, QPen
)
from paths import IMAGES_DIR, ICONS_DIR, FONTS_DIR
from html import escape
from math import ceil
from time import monotonic
from pathlib import Path
import os


class OutlinedTimerLabel(QLabel):
    def __init__(self, colors):
        super().__init__()
        self.colors = colors
        self.display_text = ""
        self.setMargin(3)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        metrics = QFontMetricsF(self.font())
        rect = self.contentsRect()
        x = rect.center().x() - metrics.horizontalAdvance(self.display_text) / 2
        baseline = rect.center().y() + (metrics.ascent() - metrics.descent()) / 2
        outline = QPen(QColor("white"), 1)
        outline.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        for index, char in enumerate(self.display_text):
            path = QPainterPath()
            offset = metrics.horizontalAdvance(self.display_text[:index])
            path.addText(x + offset, baseline, self.font(), char)
            painter.setPen(outline)
            painter.setBrush(QColor(self.colors[index % len(self.colors)]))
            painter.drawPath(path)


class Pomodoro(QWidget):
    COLORS = [
        "#FF6584",
        "#FF914D",
        "#FFC800",
        "#A8C94A",
        "#82C4D8",
    ]

    def __init__(self):
        super().__init__()

        self.font_family = self.load_font()
        self.durations = {"focus": 25, "short_break": 5, "long_break": 15}
        self.phase = "focus"
        self.completed_sessions = 0
        self.remaining_seconds = self.durations[self.phase] * 60
        self.deadline = None
        self.timer = QTimer(self)
        self.timer.setInterval(200)
        self.timer.timeout.connect(self.tick)
        self.alarm = QSoundEffect(self)
        self.alarm.setVolume(0.7)
        self.alarm.setLoopCount(1)
        alarm_path = Path(os.environ.get("SystemRoot", "C:/Windows")) / "Media" / "Alarm01.wav"
        if alarm_path.is_file():
            self.alarm.setSource(QUrl.fromLocalFile(str(alarm_path)))
        self.setup_content()
        self.refresh_display()

    def load_font(self):
        font_id = QFontDatabase.addApplicationFont(
            str(FONTS_DIR / "DynaPuff-Bold.ttf")
        )

        if font_id == -1:
            raise RuntimeError("Não foi possível carregar a fonte")

        return QFontDatabase.applicationFontFamilies(font_id)[0]

    def colorize_text(self, text):
        result = ""

        for index, char in enumerate(text):
            color = self.COLORS[index % len(self.COLORS)]

            result += (
                f'<span style="color: {color};">'
                f'{escape(char)}</span>'
            )

        return result

    def setup_content(self):
        layout = QHBoxLayout(self)

        layout.addWidget(self.setup_image(), 1)
        layout.addWidget(self.setup_timer(), 1)

    def setup_image(self):
        image = QLabel()

        pixmap = QPixmap(str(IMAGES_DIR / "HiPaint_1798258316116.png"))
        if pixmap.isNull():
            pixmap = QIcon(str(ICONS_DIR / "nav-tomato.svg")).pixmap(200, 200)

        if not pixmap.isNull():
            image.setPixmap(pixmap.scaled(
                200, 200,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            image.setText("Pomodoro")

        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image.setMinimumHeight(214)
        image.setContentsMargins(0, 24, 0, 0)
        self.jump_animation = QVariantAnimation(image)
        self.jump_animation.setDuration(2000)
        self.jump_animation.setStartValue(24)
        self.jump_animation.setKeyValueAt(0.5, 0)
        self.jump_animation.setEndValue(24)
        self.jump_animation.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.jump_animation.setLoopCount(-1)
        self.jump_animation.valueChanged.connect(
            lambda offset: image.setContentsMargins(0, int(offset), 0, 24 - int(offset))
        )
        self.jump_animation.start()

        return image

    def setup_timer(self):
        container = QWidget()
        layout = QVBoxLayout(container)

        self.settings_button = self.create_button("pomodoro-settings.svg")
        self.settings_button.setToolTip("Configurar duração dos ciclos")
        self.settings_button.setAccessibleName("Configurar duração dos ciclos")
        self.settings_button.clicked.connect(self.open_settings)
        self.phase_label = QLabel()
        self.phase_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.session_label = QLabel()
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.timer_label = OutlinedTimerLabel(self.COLORS)

        self.timer_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.timer_label.setTextFormat(
            Qt.TextFormat.RichText
        )

        font = QFont(self.font_family)
        font.setPixelSize(48)
        font.setBold(True)

        self.timer_label.setFont(font)

        self.update_timer_display("25:00")

        layout.addWidget(
            self.settings_button,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        layout.addStretch()
        layout.addWidget(self.phase_label)
        layout.addWidget(self.timer_label)
        layout.addWidget(self.session_label)
        layout.addWidget(self.setup_controls())
        layout.addStretch()

        return container

    def update_timer_display(self, time):
        self.timer_label.display_text = time
        self.timer_label.setText(
            self.colorize_text(time)
        )
        self.timer_label.update()

    def setup_controls(self):
        container = QWidget()
        container.setObjectName("controls")

        layout = QHBoxLayout(container)

        self.pause_button = self.create_button("pomodoro-pause.svg")
        self.reset_button = self.create_button("pomodoro-reset.svg")
        self.switch_button = self.create_button("pomodoro-next.svg")
        self.pause_button.clicked.connect(self.toggle_timer)
        self.reset_button.clicked.connect(self.reset_timer)
        self.switch_button.clicked.connect(self.skip_phase)
        self.reset_button.setToolTip("Reiniciar período atual")
        self.reset_button.setAccessibleName("Reiniciar período atual")
        self.switch_button.setToolTip("Avançar para o próximo período")
        self.switch_button.setAccessibleName("Avançar para o próximo período")

        layout.addWidget(self.pause_button)
        layout.addWidget(self.reset_button)
        layout.addWidget(self.switch_button)

        container.setStyleSheet("""
            QWidget#controls {
                background-color: #efb0bf;
                border-radius: 12px;
            }
        """)

        return container

    def refresh_display(self):
        minutes, seconds = divmod(self.remaining_seconds, 60)
        self.update_timer_display(f"{minutes:02d}:{seconds:02d}")
        names = {"focus": "Foco", "short_break": "Pausa curta", "long_break": "Pausa longa"}
        self.phase_label.setText(names[self.phase])
        self.session_label.setText(f"Sessões concluídas: {self.completed_sessions}")
        running = self.timer.isActive()
        self.pause_button.setIcon(QIcon(str(ICONS_DIR / ("pomodoro-pause.svg" if running else "pomodoro-play.svg"))))
        action = "Pausar" if running else "Iniciar / continuar"
        self.pause_button.setToolTip(action)
        self.pause_button.setAccessibleName(action)

    def toggle_timer(self):
        if self.timer.isActive():
            self.tick()
            self.timer.stop()
            self.deadline = None
        else:
            self.deadline = monotonic() + self.remaining_seconds
            self.timer.start()
        self.refresh_display()

    def tick(self):
        if self.deadline is None:
            return
        self.remaining_seconds = max(0, ceil(self.deadline - monotonic()))
        if self.remaining_seconds == 0:
            self.timer.stop()
            self.deadline = None
            self.advance_phase(completed=True)
            self.play_alarm()
        self.refresh_display()

    def play_alarm(self):
        if self.alarm.status() == QSoundEffect.Status.Ready:
            self.alarm.stop()
            self.alarm.play()
        else:
            QApplication.beep()

    def reset_timer(self):
        self.timer.stop()
        self.deadline = None
        self.remaining_seconds = self.durations[self.phase] * 60
        self.refresh_display()

    def advance_phase(self, completed=False):
        if self.phase == "focus":
            if completed:
                self.completed_sessions += 1
            self.phase = (
                "long_break" if completed and self.completed_sessions % 4 == 0
                else "short_break"
            )
        else:
            self.phase = "focus"
        self.reset_timer()

    def skip_phase(self):
        self.advance_phase()

    def open_settings(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Configurar Pomodoro")
        layout = QFormLayout(dialog)
        fields = {}
        for key, label in (
            ("focus", "Foco (minutos)"),
            ("short_break", "Pausa curta (minutos)"),
            ("long_break", "Pausa longa (minutos)"),
        ):
            field = QSpinBox()
            field.setRange(1, 180)
            field.setValue(self.durations[key])
            layout.addRow(label, field)
            fields[key] = field
        layout.addRow(QLabel("Salvar reinicia o período atual.\nO próximo período começa ao clicar em iniciar."))
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.durations = {key: field.value() for key, field in fields.items()}
            self.reset_timer()

    def create_button(self, icon_name):
        button = QPushButton()

        button.setIcon(QIcon(str(ICONS_DIR / icon_name)))
        button.setIconSize(QSize(24, 24))
        button.setFixedSize(36, 36)

        button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
            }
        """)

        return button
