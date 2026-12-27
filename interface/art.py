from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPen


def pen(color, width=1):
    return QPen(QColor(color), width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
