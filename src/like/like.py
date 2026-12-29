from PySide6.QtWidgets import QWidget, QLabel

class Like(QWidget):
    def __init__(self):
        super().__init__()

        self.setup_content()

    def setup_content(self):
        self.label = QLabel("Página de teste Like", self)
        self.label.move(20, 20)