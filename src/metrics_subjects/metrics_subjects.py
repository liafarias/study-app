from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QVBoxLayout, QWidget,
)


def format_duration(minutes):
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h {minutes:02d}min"


class SubjectsPie(QWidget):
    def __init__(self):
        super().__init__()
        self.slices = []
        self.setMinimumSize(180, 180)
        self.setAccessibleName("Distribuição do tempo estudado por matéria")

    def set_slices(self, slices):
        self.slices = slices
        self.setToolTip("\n".join(
            f"{subject}: {format_duration(minutes)}"
            for subject, minutes, color in slices
        ))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        diameter = max(1, min(self.width(), self.height()) - 18)
        rect = QRectF((self.width() - diameter) / 2, (self.height() - diameter) / 2, diameter, diameter)
        painter.setPen(Qt.PenStyle.NoPen)
        total = sum(minutes for subject, minutes, color in self.slices)
        if not total:
            painter.setBrush(QColor(255, 255, 255, 45))
            painter.drawEllipse(rect)
            painter.setPen(QColor("white"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "Sem estudos\nregistrados")
            return
        start = 90 * 16
        accumulated = 0
        for subject, minutes, color in self.slices:
            end = round((accumulated + minutes) / total * 360 * 16)
            span = end - round(accumulated / total * 360 * 16)
            painter.setBrush(color)
            painter.drawPie(rect, start, -span)
            start -= span
            accumulated += minutes


class MetricsSubjects(QWidget):
    def __init__(self):
        super().__init__()
        self.records = []
        self.subject_minutes = {}
        self.setup_content()
        self.refresh()

    def set_records(self, records):
        self.records = [dict(record) for record in records]
        self.subject_minutes = {}
        names = {}
        for record in self.records:
            subject = record.get("subject", "").strip()
            if subject:
                subject = names.setdefault(subject.casefold(), subject)
                self.subject_minutes[subject] = self.subject_minutes.get(subject, 0) + record["minutes"]
        self.refresh()

    def setup_content(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 8)
        layout.setSpacing(4)
        self.total_label = QLabel()
        layout.addWidget(self.total_label)
        content = QHBoxLayout()
        self.chart = SubjectsPie()
        content.addWidget(self.chart, 1)
        self.subject_list = QListWidget()
        self.subject_list.setAccessibleName("Matérias estudadas e horas acumuladas")
        self.subject_list.setMinimumWidth(180)
        self.subject_list.setWordWrap(True)
        self.subject_list.setIconSize(QSize(12, 12))
        self.subject_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.subject_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.subject_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content.addWidget(self.subject_list, 1)
        layout.addLayout(content, 1)
        self.setStyleSheet("""
            QLabel { color: white; font-size: 13px; }
            QListWidget { background: transparent; border: none; outline: none;
                          color: white; font-size: 14px; }
            QListWidget::item { padding: 6px 3px; border-radius: 5px; }
            QListWidget::item:selected { background: #d889a0; }
        """)

    def refresh(self):
        self.subject_list.clear()
        slices = []
        subjects = sorted(self.subject_minutes.items(), key=lambda entry: (-entry[1], entry[0].casefold()))
        for index, (subject, minutes) in enumerate(subjects):
            if minutes <= 0:
                continue
            color = QColor.fromHsvF((.94 + index * .61803398875) % 1, .35, .98)
            slices.append((subject, minutes, color))
            swatch = QPixmap(12, 12)
            swatch.fill(color)
            item = QListWidgetItem(QIcon(swatch), f"{subject}\n{format_duration(minutes)}")
            item.setToolTip(f"{subject}: {format_duration(minutes)}")
            self.subject_list.addItem(item)
        self.chart.set_slices(slices)
        self.total_label.setText(f"Total por matéria: {format_duration(sum(self.subject_minutes.values()))}")
