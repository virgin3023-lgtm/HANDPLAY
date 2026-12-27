from PySide6.QtWidgets import QWidget, QGridLayout


class CardGrid(QWidget):
    def __init__(self):
        super().__init__()
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(12)
        self.cards = []
        self.columns = 0

    def add_card(self, card):
        self.cards.append(card)
        self.columns = 0
        self.reflow()

    def reflow(self):
        columns = 3 if self.width() >= 750 else 2 if self.width() >= 490 else 1
        if columns == self.columns:
            return
        self.columns = columns
        for card in self.cards:
            self.grid.removeWidget(card)
        for col in range(3):
            self.grid.setColumnStretch(col, 1 if col < columns else 0)
        for i, card in enumerate(self.cards):
            self.grid.addWidget(card, i // columns, i % columns)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reflow()
