import json
from datetime import date, datetime, timedelta
from uuid import uuid4

from PySide6.QtCore import QDateTime, QEvent, QRectF, QSettings, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QPainter
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QCompleter, QDateTimeEdit, QDialog, QDialogButtonBox, QFormLayout,
    QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMessageBox,
    QPushButton, QSpinBox, QVBoxLayout, QWidget,
)
from paths import ICONS_DIR


class WeeklyChart(QWidget):
    def __init__(self):
        super().__init__()
        self.values = [0] * 7
        self.setMinimumSize(220, 130)
        self.setAccessibleName("Horas estudadas de segunda a domingo")

    def set_values(self, values):
        self.values = values
        self.setToolTip("\n".join(
            f"{day}: {minutes // 60}h {minutes % 60:02d}min"
            for day, minutes in zip(("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"), values)
        ))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = QFont(self.font())
        font.setPixelSize(10)
        painter.setFont(font)
        bottom = self.height() - 25
        plot_height = max(1, bottom - 25)
        step = (self.width() - 16) / 7
        maximum = max(60, max(self.values))
        painter.setPen(QColor(255, 255, 255, 80))
        painter.drawLine(8, bottom, self.width() - 8, bottom)
        for index, (day, minutes) in enumerate(zip(
            ("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"), self.values
        )):
            height = max(2, minutes / maximum * plot_height)
            x = 8 + index * step
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("white") if minutes else QColor(255, 255, 255, 65))
            painter.drawRoundedRect(QRectF(x + step * .2, bottom - height, step * .6, height), 3, 3)
            painter.setPen(QColor("white"))
            value = f"{minutes / 60:.1f}".replace(".", ",") + "h" if minutes else "0h"
            painter.drawText(QRectF(x, bottom - height - 20, step, 18), Qt.AlignmentFlag.AlignCenter, value)
            painter.drawText(QRectF(x, bottom + 4, step, 18), Qt.AlignmentFlag.AlignCenter, day)


class SubjectSelector(QComboBox):
    subject_added = Signal(str)

    def __init__(self, subjects):
        super().__init__()
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.addItems(subjects)
        self.setCurrentIndex(-1)
        self.lineEdit().setPlaceholderText("Selecione ou digite e pressione Enter")
        self.completer().setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.lineEdit().installEventFilter(self)

    def register_subject(self):
        text = self.currentText().strip()
        if not text:
            return ""
        for index in range(self.count()):
            if self.itemText(index).casefold() == text.casefold():
                self.setCurrentIndex(index)
                return self.itemText(index)
        self.addItem(text)
        self.setCurrentIndex(self.count() - 1)
        self.subject_added.emit(text)
        return text

    def eventFilter(self, watched, event):
        if watched is self.lineEdit() and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.register_subject()
                self.completer().popup().hide()
                return True
        return super().eventFilter(watched, event)


class MetricsHours(QWidget):
    records_changed = Signal(list)

    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else QSettings(
            QSettings.Format.IniFormat, QSettings.Scope.UserScope, "StudyApp", "MetricsHours"
        )
        self.records = []
        self.subjects = []
        self.setup_content()
        self.load_records()
        self.subjects = self.settings.value("subjects", [], type=list)
        self.subjects = [subject for subject in self.subjects if isinstance(subject, str) and subject.strip()]
        for record in self.records:
            subject = record.get("subject", "")
            if subject and subject not in self.subjects:
                self.subjects.append(subject)
        self.refresh()
        self.refresh_timer = QTimer(self)
        self.refresh_timer.setInterval(60000)
        self.refresh_timer.timeout.connect(self.refresh_chart)
        self.refresh_timer.start()

    def setup_content(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 8)
        layout.setSpacing(4)
        toolbar = QHBoxLayout()
        self.add_button = self.create_button("add.svg", "Adicionar horas estudadas")
        self.add_button.setObjectName("addHoursButton")
        self.delete_button = self.create_button("trash.svg", "Excluir registro selecionado")
        self.delete_button.setObjectName("deleteHoursButton")
        self.add_button.clicked.connect(self.add_record)
        self.delete_button.clicked.connect(self.delete_record)
        self.delete_button.setEnabled(False)
        self.week_label = QLabel()
        toolbar.addWidget(self.week_label, 1, Qt.AlignmentFlag.AlignLeft)
        toolbar.addWidget(self.add_button)
        toolbar.addWidget(self.delete_button)
        layout.addLayout(toolbar)
        content = QHBoxLayout()
        self.chart = WeeklyChart()
        content.addWidget(self.chart, 3)
        self.history = QListWidget()
        self.history.setAccessibleName("Histórico de horas estudadas")
        self.history.setToolTip("Selecione um registro e clique na lixeira para excluir")
        self.history.setMinimumWidth(165)
        self.history.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.history.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.history.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.history.itemSelectionChanged.connect(
            lambda: self.delete_button.setEnabled(bool(self.history.selectedItems()))
        )
        content.addWidget(self.history, 2)
        layout.addLayout(content, 1)
        self.setStyleSheet("""
            QLabel { color: white; font-size: 12px; }
            QListWidget { background: transparent; border: none; outline: none;
                          color: white; font-size: 12px; }
            QListWidget::item { padding: 5px 3px; border-radius: 5px; }
            QListWidget::item:selected { background: #d889a0; }
            QPushButton { background: #efb0bf; border: none; border-radius: 6px; }
            QPushButton:hover { background: #d889a0; }
            QPushButton:disabled { background: rgba(239, 176, 191, 80); }
            QPushButton#addHoursButton, QPushButton#addHoursButton:hover,
            QPushButton#deleteHoursButton, QPushButton#deleteHoursButton:hover,
            QPushButton#deleteHoursButton:disabled {
                background: transparent;
            }
        """)

    def create_button(self, filename, label):
        button = QPushButton()
        button.setIcon(QIcon(str(ICONS_DIR / filename)))
        button.setIconSize(QSize(22, 22))
        button.setFixedSize(30, 30)
        button.setToolTip(label)
        button.setAccessibleName(label)
        return button

    def add_record(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Registrar estudo")
        form = QFormLayout(dialog)
        subject = SubjectSelector(self.subjects)
        subject.subject_added.connect(self.add_subject)
        form.addRow("Assunto:", subject)
        timestamp = QDateTimeEdit(QDateTime.currentDateTime())
        timestamp.setDisplayFormat("dd/MM/yyyy HH:mm")
        timestamp.setCalendarPopup(True)
        form.addRow("Dia e horário:", timestamp)
        hours = QSpinBox()
        hours.setRange(0, 24)
        hours.setValue(1)
        minutes = QSpinBox()
        minutes.setRange(0, 59)
        form.addRow("Horas estudadas:", hours)
        form.addRow("Minutos:", minutes)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        def validate():
            total = hours.value() * 60 + minutes.value()
            buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(0 < total <= 1440)
        hours.valueChanged.connect(validate)
        minutes.valueChanged.connect(validate)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            selected_subject = subject.register_subject()
            self.records.append({
                "id": str(uuid4()),
                "timestamp": timestamp.dateTime().toPython().isoformat(timespec="minutes"),
                "minutes": hours.value() * 60 + minutes.value(),
                "subject": selected_subject,
            })
            self.save_records()
            self.refresh()

    def add_subject(self, subject):
        if subject.casefold() not in [name.casefold() for name in self.subjects]:
            self.subjects.append(subject)
            self.settings.setValue("subjects", self.subjects)
            self.settings.sync()

    def delete_record(self):
        item = self.history.currentItem()
        if item is None:
            return
        record_id = item.data(Qt.ItemDataRole.UserRole)
        self.records = [record for record in self.records if record["id"] != record_id]
        self.save_records()
        self.refresh()

    def refresh(self):
        self.history.clear()
        for record in sorted(self.records, key=lambda record: record["timestamp"], reverse=True):
            timestamp = datetime.fromisoformat(record["timestamp"])
            hours, minutes = divmod(record["minutes"], 60)
            item = QListWidgetItem(f"{timestamp:%d/%m/%Y %H:%M}\n{hours}h {minutes:02d}min")
            item.setData(Qt.ItemDataRole.UserRole, record["id"])
            self.history.addItem(item)
        self.delete_button.setEnabled(False)
        self.refresh_chart()
        self.records_changed.emit([dict(record) for record in self.records])

    def refresh_chart(self):
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        sunday = monday + timedelta(days=6)
        self.week_label.setText(f"{monday:%d/%m} – {sunday:%d/%m}")
        values = [0] * 7
        for record in self.records:
            day = datetime.fromisoformat(record["timestamp"]).date()
            offset = (day - monday).days
            if 0 <= offset < 7:
                values[offset] += record["minutes"]
        self.chart.set_values(values)

    def save_records(self):
        self.settings.setValue("records", json.dumps(self.records, ensure_ascii=False))
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            QMessageBox.warning(self, "Horas estudadas", "Não foi possível salvar os registros.")

    def load_records(self):
        try:
            records = json.loads(self.settings.value("records", "[]"))
            if not isinstance(records, list):
                raise ValueError("Registros inválidos")
            for record in records:
                if (not isinstance(record, dict)
                    or not isinstance(record.get("id"), str)
                    or type(record.get("minutes")) is not int
                    or not 0 < record["minutes"] <= 1440
                    or not isinstance(record.get("timestamp"), str)
                    or not isinstance(record.get("subject", ""), str)):
                    raise ValueError("Registro inválido")
                datetime.fromisoformat(record["timestamp"])
            self.records = records
        except (TypeError, ValueError):
            QMessageBox.warning(self, "Horas estudadas", "Não foi possível carregar os registros salvos.")
