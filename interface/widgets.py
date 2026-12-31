from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QLinearGradient, QPolygonF, QImage
from PySide6.QtWidgets import QLabel, QWidget, QPushButton, QFrame, QVBoxLayout

from interface.art import pen


def label(text, style="", wrap=False):
    w = QLabel(text)
    if style:
        w.setObjectName(style)
    w.setWordWrap(wrap)
    return w


def button(text, callback, primary=False):
    b = QPushButton(text)
    if primary:
        b.setObjectName("primary")
    b.clicked.connect(callback)
    return b


def panel(name="panel"):
    f = QFrame()
    f.setObjectName(name)
    return f


class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        self.image = QImage()
        self.paused = False
        self.pause_message = "Пауза · Покажите кисть камере"
        self.setMinimumSize(400, 225)

    def set_image(self, image):
        self.image = image
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#10131c"))
        if not self.image.isNull():
            size = self.image.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
            rect = QRectF((self.width()-size.width())/2, (self.height()-size.height())/2, size.width(), size.height())
            p.drawImage(rect, self.image)
            if self.paused:
                p.fillRect(rect, QColor(15, 20, 28, 155))
                p.setPen(QColor("#ffffff"))
                p.drawText(rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.pause_message)
        else:
            p.setPen(QColor("#5ed7d0"))
            p.drawText(self.rect().adjusted(24, 24, -24, -24),
                       Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
                       "Игровое поле загружается…")
        p.end()


class LessonArt(QWidget):
    def __init__(self):
        super().__init__()
        self.mode = "hand"
        self.setMinimumHeight(190)

    def set_mode(self, mode):
        self.mode = mode
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(self.width()/400, self.height()/190)
        p.fillRect(QRectF(0,0,400,190), QColor("#111c2c"))
        p.setPen(pen("#24364d"))
        for x in range(0,400,20):
            p.drawLine(x,0,x,190)
        for y in range(0,190,20):
            p.drawLine(0,y,400,y)
        directions = {"left": (85,95), "right": (315,95), "up": (200,25), "down": (200,165)}
        if self.mode in directions:
            x,y = directions[self.mode]
            p.setPen(pen("#55efbf", 5))
            p.drawLine(QPointF(200,95), QPointF(x,y))
            import math
            a = math.atan2(y-95, x-200)
            p.drawLine(QPointF(x,y), QPointF(x-19*math.cos(a-.55),y-19*math.sin(a-.55)))
            p.drawLine(QPointF(x,y), QPointF(x-19*math.cos(a+.55),y-19*math.sin(a+.55)))
            p.setBrush(QColor("#55efbf"))
            p.drawEllipse(QPointF(200,95), 12, 12)
        elif self.mode in ("slash", "combo"):
            p.setPen(pen("#ff668c", 2))
            for x in ([200] if self.mode == "slash" else [144,256]):
                p.drawEllipse(QPointF(x,95), 21, 21)
            p.setPen(pen("#55efbf", 3))
            p.drawLine(85,125,315,65)
        elif self.mode == "pinch":
            p.setPen(pen("#55efbf", 4))
            p.drawEllipse(QPointF(200,95), 26, 26)
            p.drawLine(135,45,190,86)
            p.drawLine(135,145,190,104)
            p.drawEllipse(QPointF(190,86), 6, 6)
            p.drawEllipse(QPointF(190,104), 6, 6)
        else:
            p.setPen(pen("#55efbf", 4))
            p.drawRoundedRect(QRectF(167,85,66,65), 17,17)
            for x, top in ((173,51),(190,34),(207,40),(224,59)):
                p.drawLine(x,92,x,top)
            p.drawLine(170,117,145,90)
        p.end()
