from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath
from PySide6.QtWidgets import QWidget
from interface.art import pen


class ShowcaseArt(QWidget):
    """Original vector illustrations for the launcher."""
    def __init__(self, mode="hand"):
        super().__init__()
        self.mode = mode
        self.setMinimumHeight(100)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(self.width()/360, self.height()/180)
        p.fillRect(QRectF(0,0,360,180), QColor("#111814"))
        p.setPen(pen("#202c24"))
        for x in range(0,360,24):
            p.drawLine(x,0,x,180)
        for y in range(0,180,24):
            p.drawLine(0,y,360,y)
        if self.mode == "hand":
            pts = [(170,156),(132,132),(107,110),(89,92),(75,80),
                   (125,82),(120,53),(118,32),(118,15),
                   (154,72),(155,42),(157,22),(159,7),
                   (183,77),(188,50),(192,31),(196,18),
                   (208,92),(221,69),(229,52),(235,40)]
            for chain in ((0,1,2,3,4),(0,5,6,7,8),(5,9,10,11,12),
                          (9,13,14,15,16),(13,17,18,19,20),(0,17)):
                p.setPen(pen("#a5c85a", 2))
                for a,b in zip(chain,chain[1:]):
                    p.drawLine(QPointF(*pts[a]), QPointF(*pts[b]))
            p.setBrush(QColor("#d8bd83"))
            p.setPen(Qt.PenStyle.NoPen)
            for x,y in pts:
                p.drawEllipse(QPointF(x,y),3,3)
        elif self.mode == "FRUIT SLASH":
            for x,y,r,c in ((116,105,24,"#e7b45f"),(184,67,20,"#a5c85a"),(247,116,26,"#e06c5e")):
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(c))
                p.drawEllipse(QPointF(x,y),r,r)
            p.setPen(pen("#e9eee7",3))
            p.drawLine(75,145,280,35)
        else:
            p.setBrush(Qt.BrushStyle.NoBrush)
            for r in (20,38,58,77):
                p.setPen(pen("#a5c85a",2))
                p.drawEllipse(QPointF(180,90),r,r*.75)
            p.setBrush(QColor("#e7b45f"))
            p.drawEllipse(QPointF(180,90),12,12)
        p.end()
