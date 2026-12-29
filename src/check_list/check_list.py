import json

from PySide6.QtCore import Qt, QSettings, QSignalBlocker
from paths import ICONS_DIR
from PySide6.QtWidgets import (
    QAbstractItemView, QDialog, QDialogButtonBox, QHBoxLayout, QInputDialog,
    QListWidget, QListWidgetItem, QMessageBox, QPushButton, QWidget,
)

class Checklist(QWidget):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else QSettings(
            QSettings.Format.IniFormat, QSettings.Scope.UserScope,
            "StudyApp", "Checklist"
        )
        self.setup_content()
        self.load_tasks()

    def setup_content(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 4, 14, 8)
        layout.setSpacing(6)

        self.add_button = QPushButton("+")
        self.add_button.setObjectName("addTaskButton")
        self.add_button.setFixedSize(40, 40)
        self.add_button.setToolTip("Adicionar assunto")
        self.add_button.setAccessibleName("Adicionar assunto")
        self.add_button.clicked.connect(self.add_task)

        self.task_list = QListWidget()
        self.task_list.setAccessibleName("Lista de tarefas")
        self.task_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.task_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.task_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.task_list.setWordWrap(True)
        self.task_list.setSpacing(2)
        self.task_list.itemChanged.connect(self.update_task)
        self.task_list.itemDoubleClicked.connect(self.remove_task)
        self.task_list.setToolTip("Dois cliques em uma tarefa para excluir")
        layout.addWidget(self.task_list, 1)
        layout.addWidget(self.add_button, alignment=Qt.AlignmentFlag.AlignTop)

        self.setStyleSheet("""
            QListWidget {
                background: transparent;
                border: none;
                outline: none;
                color: white;
                font-size: 18px;
            }
            QListWidget::item { padding: 6px; border-radius: 5px; }
            QListWidget::item:selected { background-color: #d889a0; }
            QListWidget::indicator {
                width: 24px;
                height: 24px;
                border: none;
                border-radius: 4px;
                background-color: white;
            }
            QListWidget::indicator:checked {
                image: url("CHECKED_ICON");
            }
            QPushButton {
                background-color: #efb0bf;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 5px 10px;
            }
            QPushButton:hover { background-color: #d889a0; }
            QPushButton#addTaskButton, QPushButton#addTaskButton:hover {
                background: transparent;
                font-size: 30px;
                padding: 0;
            }
            QPushButton:disabled { color: white; }
        """.replace("CHECKED_ICON", (ICONS_DIR / "checklist-checked.svg").as_posix()))

    def add_task(self):
        dialog = QInputDialog(self)
        dialog.setWindowTitle("Novo assunto")
        dialog.setLabelText("Assunto:")
        dialog.setInputMode(QInputDialog.InputMode.TextInput)
        dialog.setOkButtonText("OK")
        dialog.setCancelButtonText("Cancelar")
        dialog.ensurePolished()
        buttons = dialog.findChild(QDialogButtonBox)
        ok_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok_button.setEnabled(False)
        dialog.textValueChanged.connect(
            lambda text: ok_button.setEnabled(bool(text.strip()))
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        text = dialog.textValue().strip()
        if not text:
            return
        item = QListWidgetItem(text)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Unchecked)
        self.task_list.addItem(item)
        self.task_list.scrollToItem(item)
        self.task_list.setFocus()
        self.save_tasks()

    def update_task(self, item):
        completed = item.checkState() == Qt.CheckState.Checked
        font = item.font()
        if font.strikeOut() != completed:
            font.setStrikeOut(completed)
            with QSignalBlocker(self.task_list):
                item.setFont(font)
        self.save_tasks()

    def remove_task(self, item):
        self.task_list.takeItem(self.task_list.row(item))
        self.save_tasks()

    def save_tasks(self):
        tasks = [
            {
                "text": self.task_list.item(index).text(),
                "completed": self.task_list.item(index).checkState() == Qt.CheckState.Checked,
            }
            for index in range(self.task_list.count())
        ]
        self.settings.setValue("tasks", json.dumps(tasks, ensure_ascii=False))
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            QMessageBox.warning(self, "Checklist", "Não foi possível salvar a lista de tarefas.")

    def load_tasks(self):
        try:
            tasks = json.loads(self.settings.value("tasks", "[]"))
            if not isinstance(tasks, list) or any(
                not isinstance(task, dict)
                or not isinstance(task.get("text"), str)
                or not isinstance(task.get("completed"), bool)
                for task in tasks
            ):
                raise ValueError("Lista de tarefas inválida")
        except (TypeError, ValueError):
            QMessageBox.warning(self, "Checklist", "Não foi possível carregar a lista de tarefas salva.")
            return
        with QSignalBlocker(self.task_list):
            for task in tasks:
                item = QListWidgetItem(task["text"])
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(
                    Qt.CheckState.Checked if task["completed"] else Qt.CheckState.Unchecked
                )
                font = item.font()
                font.setStrikeOut(task["completed"])
                item.setFont(font)
                self.task_list.addItem(item)
