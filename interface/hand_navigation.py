import time
from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import QLabel, QPushButton
from core.events import Kind
from vision.control_space import screen_point
from games.pointer import Pointer
from vision.hand_position import palm_position


class HandNavigation:
    def __init__(self, window):
        self.window = window
        self.cursor = QLabel("●", window)
        self.cursor.setStyleSheet("color:#9bc6ff; background:transparent; font-size:22px;")
        self.cursor.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.cursor.setFixedSize(24, 24)
        self.cursor.hide()
        self.hover = None
        self.hover_since = 0
        self.fist_since = None
        self.back_fired = False
        self.position = None
        self.pointer = Pointer()
        self.last_frame = None
        self.dwell_started = None
        self.dwell_fired = False

    def highlight(self, widget):
        if self.hover is widget:
            return
        for w, value in ((self.hover, False), (widget, True)):
            if w:
                w.setProperty("handHover", value)
                w.style().unpolish(w)
                w.style().polish(w)
        self.hover = widget
        self.hover_since = time.monotonic()
        self.dwell_started = self.hover_since
        self.dwell_fired = False

    def frame(self, frame):
        if self.window.page == "Game" or not frame.hands:
            self.position = None
            self.pointer = Pointer()
            self.last_frame = None
            self.cursor.hide()
            self.highlight(None)
            self.fist_since = None
            return
        x,y = palm_position(frame.hands[0])
        w = self.window
        x,y = self.window.mapper.map(x,y)
        dt = min(.08, max(.001, frame.timestamp-self.last_frame)) if self.last_frame else 1/30
        self.last_frame = frame.timestamp
        self.pointer.observe((x*960,y*540), frame.hands[0].identity, frame.timestamp)
        px,py = self.pointer.advance(dt, .55)
        x,y = px/960, py/540
        point = QPoint(round(x*(w.width()-1)), round(y*(w.height()-1)))
        self.cursor.move(point - QPoint(12,12))
        self.cursor.show()
        self.cursor.raise_()
        child = w.childAt(point)
        while child and not isinstance(child, QPushButton):
            child = child.parentWidget()
            if child is w:
                child = None
        self.highlight(child if child and child.isEnabled() else None)
        if self.hover and not self.dwell_fired and time.monotonic()-self.dwell_started > 1.0:
            self.dwell_fired = True
            self.hover.click()

    def event(self, event):
        if self.window.page == "Game":
            return
