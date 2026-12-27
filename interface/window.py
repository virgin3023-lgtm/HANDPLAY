import time
import pygame as pg
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import (QMainWindow, QWidget, QFrame, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QScrollArea, QComboBox, QCheckBox, QSlider,
    QSpinBox, QMessageBox, QSizePolicy, QGraphicsOpacityEffect, QDialog)

from core.events import Kind
from core.paths import data_path
from core.storage import Store
from core.session import Sessions, Sounds, GAMES
from vision.gestures import GestureEngine
from vision.camera import CameraWorker
from tutorial import Lesson
from interface.widgets import label, button, panel, Canvas, LessonArt
from interface.style import STYLE
from interface.fonts import load_fonts
from interface.responsive import CardGrid
from interface.hand_navigation import HandNavigation
from vision.calibration import ControlMapper
from core.demo import DemoPilot
from games.pointer import Pointer
from interface.showcase_art import ShowcaseArt


DESCRIPTIONS = {
    "FRUIT SLASH": "Пересекайте летящие цели пальцем, собирайте комбо и избегайте опасных сфер.",
    "GRAVITY LAB": "Захватывайте энергетические ядра и переносите их в приёмную зону.",
}


def column(widget, margins=0, spacing=12):
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(margins, margins, margins, margins)
    layout.setSpacing(spacing)
    return layout


def row(widget=None, spacing=12):
    layout = QHBoxLayout(widget) if widget else QHBoxLayout()
    layout.setSpacing(spacing)
    if not widget:
        layout.setContentsMargins(0,0,0,0)
    return layout


class Window(QMainWindow):
    def __init__(self, replay=None):
        super().__init__()
        load_fonts()
        self.store = Store(data_path())
        self.settings = self.store.settings()
        self.engine = GestureEngine(self.settings["sensitivity"], self.settings["smoothing"])
        pg.font.init()
        self.sounds = Sounds(self.settings["volume"])
        self.sessions = Sessions(self.store, self.sounds)
        self.worker = None
        self.restart_camera = False
        self.replay = replay
        self.camera_active = False
        self.lesson = None
        self.page = ""
        self.last_tick = time.monotonic()
        self.fps_started = self.last_tick
        self.fps_frames = 0
        self.last_hand = 0
        self.resume_since = None
        self.render_paused = False
        self.mapper = ControlMapper()
        self.mapper.radius = tuple(r / self.settings["sensitivity"] for r in (.24,.20))
        self.demo = None
        self.demo_index = 0
        self.demo_elapsed = 0
        self.setWindowTitle("HANDPLAY · Play Beyond Touch")
        screen = self.screen().availableGeometry()
        self.resize(min(1200, int(screen.width()*.92)), min(780, int(screen.height()*.90)))
        self.setMinimumSize(760, 500)
        self.setStyleSheet(STYLE)
        root = QWidget()
        self.setCentralWidget(root)
        layout = row(root, 0)
        side = QFrame()
        side.setObjectName("sidebar")
        side.setMinimumWidth(192)
        side.setMaximumWidth(228)
        sl = column(side, 16, 9)
        sl.addWidget(label("HANDPLAY", "brand"))
        sl.addWidget(label("PLAY BEYOND TOUCH", "eyebrow"))
        sl.addSpacing(10)
        self.nav = {}
        names = {"Home": "Главная", "Games": "Игры", "Показ": "Показ",
                 "Tutorial": "Обучение", "Statistics": "Статистика", "Settings": "Настройки"}
        for title, caption in names.items():
            b = button(caption, lambda checked=False, t=title: self.navigate(t))
            b.setObjectName("nav")
            b.setCheckable(True)
            self.nav[title] = b
            sl.addWidget(b)
        sl.addStretch()
        sl.addWidget(label("CAMERA INPUT", "eyebrow"))
        self.preview = QLabel("Нет видеопотока")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumSize(150, 88)
        self.preview.setMaximumHeight(112)
        self.preview.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.preview.setStyleSheet("background:#0b1018; border:1px solid #263449; border-radius:12px; color:#9cacc1;")
        sl.addWidget(self.preview)
        self.camera_label = label("●  Камера выключена", "muted", True)
        sl.addWidget(self.camera_label)
        self.hand_label = label("Кисть не обнаружена", "muted", True)
        sl.addWidget(self.hand_label)
        self.camera_button = button("Включить камеру", self.toggle_camera)
        sl.addWidget(self.camera_button)
        sl.addWidget(button("Развернуть видео", self.show_camera_preview))
        sl.addWidget(button("Настроить ладонь", self.calibrate_hand))
        self.preview_dialog = None
        side_scroll = QScrollArea()
        side_scroll.setWidgetResizable(True)
        side_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        side_scroll.setMinimumWidth(192)
        side_scroll.setMaximumWidth(228)
        side_scroll.setWidget(side)
        layout.addWidget(side_scroll)
        self.body = QWidget()
        self.body_layout = column(self.body, 0, 0)
        layout.addWidget(self.body, 1)
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        self.hand_navigation = HandNavigation(self)
        if self.settings["fullscreen"]:
            self.showFullScreen()
        if self.settings["tutorial_done"]:
            self.navigate("Home")
        else:
            self.start_lesson()

    def clear(self, page, nav=None):
        if hasattr(self, "hand_navigation"):
            self.hand_navigation.highlight(None)
            self.hand_navigation.cursor.hide()
        if self.page == "Game" and page != "Game":
            self.sessions.stop()
            self.demo = None
        self.page = page
        self.lesson = None if page != "Lesson" else self.lesson
        for name, b in self.nav.items():
            b.setChecked(name == nav)
        while self.body_layout.count():
            item = self.body_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        if page != "Game":
            QTimer.singleShot(0, self.fade_in)

    def fade_in(self):
        if self.page == "Game":
            return
        previous = getattr(self, "fade", None)
        if previous:
            previous.stop()
            previous.deleteLater()
        effect = QGraphicsOpacityEffect(self.body)
        self.body.setGraphicsEffect(effect)
        effect.setOpacity(.55)
        self.fade = QPropertyAnimation(effect, b"opacity", self)
        self.fade.setDuration(160)
        self.fade.setStartValue(.55)
        self.fade.setEndValue(1.0)
        self.fade.finished.connect(lambda: self.body.setGraphicsEffect(None))
        self.fade.start()

    def content(self, title, eyebrow):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer = QWidget()
        outer_layout = QHBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        inner = QWidget()
        inner.setMaximumWidth(1100)
        lay = column(inner, 22, 14)
        lay.addWidget(label(eyebrow, "eyebrow"))
        lay.addWidget(label(title, "title"))
        outer_layout.addStretch(1)
        outer_layout.addWidget(inner, 20)
        outer_layout.addStretch(1)
        scroll.setWidget(outer)
        self.body_layout.addWidget(scroll)
        return lay

    def navigate(self, page):
        self.clear(page, page)
        if page == "Home":
            lay = self.content("HANDPLAY", "АРКАДА С УПРАВЛЕНИЕМ ЛАДОНЬЮ")
            hero = panel()
            h = row(hero, 20)
            h.setContentsMargins(26,24,22,24)
            text = row()
            left = QVBoxLayout()
            left.setSpacing(10)
            left.addWidget(label("КАМЕРА · ЖЕСТЫ · АРКАДА", "eyebrow"))
            left.addWidget(label("Играй движением.", "title"))
            left.addWidget(label("Две игры, веб-камера и только твоя рука. Выбери игру и начинай.", "muted", True))
            left.addWidget(button("ВЫБРАТЬ ИГРУ   →", lambda: self.navigate("Games"), True))
            left.addWidget(button("Посмотреть автоматическую демонстрацию", self.start_demo))
            h.addLayout(left, 1)
            illustration = ShowcaseArt()
            illustration.setMinimumSize(180, 170)
            illustration.setMaximumWidth(360)
            h.addWidget(illustration, 1)
            lay.addWidget(hero)
            lay.addWidget(label("ТВОИ ИГРЫ", "eyebrow"))
            self.cards(lay)
            lay.addStretch()
        elif page == "Games":
            lay = self.content("Выбери игру", "КОЛЛЕКЦИЯ HANDPLAY")
            lay.addWidget(label("Открой игру или сначала посмотри управление.", "muted"))
            self.cards(lay)
            lay.addStretch()
        elif page == "Показ":
            lay = self.content("Режим презентации", "HANDPLAY / SHOWCASE")
            card = panel()
            c = column(card, 22, 14)
            c.addWidget(label("Две игры · автоматический показ", "heading"))
            c.addWidget(label("Приложение последовательно запускает игры с программно созданными координатами ладони. Камера не требуется. Для живого управления выберите Games.", "muted", True))
            c.addWidget(button("Начать показ", self.start_demo, True))
            lay.addWidget(card)
            lay.addStretch()
        elif page == "Tutorial":
            lay = self.content("Tutorial", "HANDPLAY / TRAINING")
            lay.addWidget(label("Практика с проверкой жестов в реальном времени.", "muted"))
            lay.addWidget(button("Общее обучение", lambda: self.start_lesson(), True))
            for name in GAMES:
                lay.addWidget(button(name + " · Обучение", lambda checked=False, n=name: self.start_lesson(n)))
            lay.addStretch()
        elif page == "Statistics":
            self.statistics()
        elif page == "Settings":
            self.settings_page()

    def cards(self, lay):
        grid = CardGrid()
        for i, name in enumerate(GAMES):
            card = panel("card")
            c = column(card, 16, 12)
            art = ShowcaseArt(name)
            art.setMinimumHeight(145)
            art.setMaximumHeight(190)
            c.addWidget(art)
            c.addWidget(label(f"АРКАДА 0{i+1}", "eyebrow"))
            c.addWidget(label(name, "heading"))
            c.addWidget(label(DESCRIPTIONS[name], "muted", True))
            c.addStretch()
            c.addWidget(button("▶  Играть", lambda checked=False, n=name: self.start_game(n), True))
            c.addWidget(button("Обучение", lambda checked=False, n=name: self.start_lesson(n)))
            grid.add_card(card)
        lay.addWidget(grid)

    def statistics(self):
        lay = self.content("Statistics", "HANDPLAY / RECORDS")
        totals, best, records, tutorials = self.store.stats()
        summary = panel()
        s = column(summary, 18)
        s.addWidget(label(f"Партий  {totals[0]}     ·     Очки  {totals[1]}     ·     Время  {int(totals[2])} с", "heading", True))
        s.addWidget(label(f"Жесты  {totals[3]}     ·     Ошибки игры  {totals[4]}     ·     Отброшенные распознавания  {self.store.recognition_errors()}", "muted", True))
        s.addWidget(label("Завершённые уроки  " + (", ".join(tutorials) or "—"), "muted", True))
        lay.addWidget(summary)
        for name in GAMES:
            card = panel()
            c = column(card, 16, 6)
            c.addWidget(label(f"{name}     ·     Рекорд {best.get(name, 0)}", "heading"))
            for index, (score, date) in enumerate(records.get(name, []), 1):
                c.addWidget(label(f"{index}.   {score}     ·     {date}", "muted"))
            if name not in records:
                c.addWidget(label("Пока нет результатов", "muted"))
            lay.addWidget(card)
        lay.addStretch()

    def settings_page(self):
        lay = self.content("Settings", "HANDPLAY / PREFERENCES")
        card = panel()
        c = column(card, 20, 12)
        controls = {}
        def combo(key, title, items, value):
            c.addWidget(label(title))
            w = QComboBox()
            w.addItems(items)
            w.setCurrentText(str(value))
            controls[key] = w
            c.addWidget(w)
        combo("camera", "Индекс камеры", [str(i) for i in range(10)], self.settings["camera"])
        combo("resolution", "Разрешение", ["640x480", "1280x720", "1920x1080"], self.settings["resolution"])
        c.addWidget(label("Режим управления", "heading"))
        mode = QComboBox()
        mode.addItems(["Ладонь · удержание", "Жесты · движения и щипок"])
        mode.setCurrentIndex(1 if self.settings["control_mode"] == "gestures" else 0)
        c.addWidget(mode)
        c.addWidget(label("В режиме жестов фрукт нужно пересечь движением, а ядро захватить щипком и отпустить раскрытием ладони.", "muted", True))
        for key, title, low, high, value in (
            ("sensitivity", "Чувствительность", 50, 200, self.settings["sensitivity"]*100),
            ("smoothing", "Сглаживание", 0, 90, self.settings["smoothing"]*100),
            ("volume", "Громкость", 0, 100, self.settings["volume"]*100)):
            c.addWidget(label(title))
            w = QSlider(Qt.Orientation.Horizontal)
            w.setRange(low, high)
            w.setValue(int(value))
            controls[key] = w
            c.addWidget(w)
        for key, title in (("mirror", "Зеркальное изображение"), ("landmarks", "Показывать точки кисти"),
                           ("fullscreen", "Полноэкранный режим"),
                           ("low_power", "Экономный режим камеры · одна кисть, до 640 px")):
            w = QCheckBox(title)
            w.setChecked(self.settings[key])
            controls[key] = w
            c.addWidget(w)
        def apply():
            old = self.settings.copy()
            self.settings["control_mode"] = "gestures" if mode.currentIndex() else "palm"
            self.settings.update(camera=int(controls["camera"].currentText()), resolution=controls["resolution"].currentText())
            for key in ("sensitivity", "smoothing", "volume"):
                self.settings[key] = controls[key].value()/100
            self.mapper.radius = tuple(r / self.settings["sensitivity"] for r in (.24,.20))
            for key in ("mirror", "landmarks", "fullscreen", "low_power"):
                self.settings[key] = controls[key].isChecked()
            self.store.save_settings(self.settings)
            self.engine.configure(self.settings["sensitivity"], self.settings["smoothing"])
            self.sounds.volume = self.settings["volume"]
            if self.settings["fullscreen"]:
                self.showFullScreen()
            else:
                self.showNormal()
            if self.worker and any(old[k] != self.settings[k] for k in ("camera", "resolution", "mirror", "landmarks", "low_power")):
                self.restart_camera = True
                self.worker.stop()
        c.addWidget(button("Сохранить настройки", apply, True))
        c.addWidget(button("Сбросить статистику", self.reset_stats))
        lay.addWidget(card)
        lay.addStretch()

    def reset_stats(self):
        if QMessageBox.question(self, "Сброс", "Удалить результаты и прогресс обучения?") == QMessageBox.StandardButton.Yes:
            self.store.reset_stats()
            self.settings["tutorial_done"] = False

    def toggle_camera(self):
        if self.worker:
            self.restart_camera = False
            self.worker.stop()
            self.camera_button.setEnabled(False)
        else:
            self.start_camera()

    def calibrate_hand(self):
        self.mapper.begin()
        self.hand_navigation.highlight(None)
        self.hand_navigation.pointer = Pointer()
        self.hand_label.setText("Держите ладонь спокойно в удобном положении")
        if not self.worker:
            self.start_camera()

    def show_camera_preview(self):
        if self.preview_dialog and self.preview_dialog.isVisible():
            self.preview_dialog.raise_()
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Камера · HANDPLAY")
        dialog.resize(640, 420)
        layout = column(dialog, 12)
        layout.addWidget(label("Покажите кисть целиком. Линии соединяют суставы.", "muted", True))
        self.large_preview = QLabel("Камера выключена")
        self.large_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.large_preview.setMinimumSize(240, 150)
        self.large_preview.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.large_preview.setStyleSheet("background:#18191b;")
        layout.addWidget(self.large_preview, 1)
        self.preview_dialog = dialog
        dialog.show()

    def start_camera(self):
        if self.worker:
            return
        self.worker = CameraWorker(self.settings, self)
        if self.replay:
            from vision.replay import ReplayWorker
            self.worker.deleteLater()
            self.worker = ReplayWorker(self.replay, self)
        self.worker.frame_ready.connect(self.on_frame)
        self.worker.status.connect(self.on_status)
        self.worker.finished.connect(self.camera_finished)
        self.camera_button.setText("Выключить камеру")
        self.worker.start()

    def on_status(self, status):
        self.camera_active = status == "Камера активна"
        if self.camera_active and not self.mapper.ready and not self.mapper.collecting:
            self.mapper.begin()
        self.camera_label.setText("●  " + status)
        self.update_lesson_ui()

    def camera_finished(self):
        worker = self.worker
        self.worker = None
        if worker:
            worker.deleteLater()
        self.camera_active = False
        self.engine.reset()
        self.preview.clear()
        self.preview.setText("Нет видеопотока")
        if self.preview_dialog and self.preview_dialog.isVisible():
            self.large_preview.clear()
            self.large_preview.setText("Камера выключена")
        self.hand_label.setText("Кисть не обнаружена")
        self.camera_button.setEnabled(True)
        self.camera_button.setText("Включить камеру")
        if self.camera_label.text() in ("●  Камера активна", "●  Подключение"):
            self.camera_label.setText("●  Камера выключена")
        self.update_lesson_ui()
        if self.restart_camera:
            self.restart_camera = False
            self.start_camera()

    def on_frame(self, frame, image):
        self.mapper.observe(frame)
        if frame.hands:
            self.last_hand = time.monotonic()
        self.preview.setPixmap(QPixmap.fromImage(image).scaled(
            self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        if self.preview_dialog and self.preview_dialog.isVisible():
            self.large_preview.setPixmap(QPixmap.fromImage(image).scaled(
                self.large_preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        if self.page == "Lesson" and hasattr(self, "lesson_preview"):
            self.lesson_preview.setPixmap(QPixmap.fromImage(image).scaled(
                self.lesson_preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        if self.mapper.collecting:
            self.hand_label.setText("Калибровка · держите ладонь спокойно")
            return
        self.hand_label.setText(f"●  Кистей: {len(frame.hands)}" if frame.hands else "Кисть не обнаружена")
        self.hand_navigation.frame(frame)
        if self.page == "Game" and self.sessions.game:
            self.sessions.game.frame(frame)
        if self.page == "Lesson" and self.lesson:
            self.lesson.frame(frame)
        before = self.engine.rejections
        events = self.engine.process(frame)
        if self.page == "Game" and self.sessions.game and not self.sessions.game.over:
            self.sessions.game.recognition_errors += self.engine.rejections - before
        for event in events:
            self.hand_navigation.event(event)
            if (self.page == "Game" and self.sessions.game
                    and event.hand == self.sessions.game.pointer_hand):
                self.sessions.game.event(event)
            if self.page == "Lesson" and self.lesson:
                self.lesson.event(event)
        if self.page == "Lesson":
            self.update_lesson_ui()

    def start_demo(self):
        self.demo = DemoPilot()
        self.demo_index = 0
        self.demo_elapsed = 0
        self.start_game(next(iter(GAMES)))

    def next_demo(self):
        names = list(GAMES)
        self.demo_index = (self.demo_index+1) % len(names)
        self.demo_elapsed = 0
        self.demo = DemoPilot()
        self.start_game(names[self.demo_index])

    def start_game(self, name):
        if not self.demo and not self.camera_active and not self.worker:
            answer = QMessageBox.question(self, "Камера", "Включить камеру для управления игрой?")
            if answer != QMessageBox.StandardButton.Yes:
                return
            self.start_camera()
        self.clear("Game", "Games")
        self.sessions.start(name)
        if self.demo:
            self.sessions.saved = True
        self.sessions.game.relaxed = bool(self.demo) or self.settings["control_mode"] == "palm"
        self.sessions.game.map_point = self.mapper.map
        self.sessions.game.pointer_smoothing = self.settings["smoothing"]
        self.engine.reset()
        page = QWidget()
        lay = column(page, 22, 12)
        lay.addWidget(label("HANDPLAY / АВТОПОКАЗ · программный ввод" if self.demo else "HANDPLAY / LIVE SESSION", "eyebrow"))
        lay.addWidget(label(name, "title"))
        self.fps_label = label("FPS · измерение", "eyebrow")
        lay.addWidget(self.fps_label)
        instructions = ("Держите расслабленную ладонь в центре кадра. Захват выполняется удержанием."
                        if self.sessions.game.relaxed else
                        "Режим жестов · пересекайте фрукты движением. Для захвата ядра сделайте щипок, для отпускания раскройте ладонь.")
        lay.addWidget(label(instructions + " При потере кисти игра ставится на паузу.", "muted", True))
        self.canvas = Canvas()
        lay.addWidget(self.canvas, 1)
        actions = row()
        actions.addWidget(button("←  Games", lambda: self.navigate("Games")))
        actions.addWidget(button("Следующая игра" if self.demo else "Перезапуск",
                                 self.next_demo if self.demo else lambda: self.start_game(name)))
        actions.addWidget(button("Обучение", lambda: self.start_lesson(name)))
        actions.addStretch()
        lay.addLayout(actions)
        self.body_layout.addWidget(page)
        self.last_tick = time.monotonic()
        self.last_hand = 0
        self.resume_since = None
        self.render_paused = False

    def tick(self):
        now = time.monotonic()
        dt = now - self.last_tick
        self.last_tick = now
        if self.page != "Game" or not self.sessions.game:
            self.fps_started = now
            self.fps_frames = 0
            return
        if self.demo:
            self.demo_elapsed += min(dt, .05)
            if self.demo_elapsed > 20 or self.sessions.game.over:
                self.next_demo()
            self.sessions.game.frame(self.demo.frame(self.sessions.game, self.mapper, now, min(dt, .05)))
        visible = bool(self.demo) or (self.camera_active and not self.mapper.collecting and now - self.last_hand < .5)
        if not visible:
            self.resume_since = None
        elif self.resume_since is None:
            self.resume_since = now
        playing = visible and now - self.resume_since >= .35
        was_paused = self.canvas.paused
        previous_message = self.canvas.pause_message
        self.canvas.paused = not playing and not self.sessions.game.over
        if self.mapper.collecting and not self.demo:
            self.canvas.pause_message = "Калибровка · Удерживайте ладонь спокойно перед камерой"
        elif not self.camera_active and not self.demo:
            self.canvas.pause_message = "Пауза · Включите камеру слева"
        elif visible:
            self.canvas.pause_message = "Подготовка · Удерживайте ладонь в кадре"
        else:
            self.canvas.pause_message = "Пауза · Покажите кисть камере"
        if was_paused != self.canvas.paused or previous_message != self.canvas.pause_message:
            self.canvas.update()
        if self.canvas.paused and self.render_paused:
            return
        self.render_paused = self.canvas.paused
        self.fps_frames += 1
        if now-self.fps_started >= 1:
            fps = self.fps_frames / (now-self.fps_started)
            self.fps_label.setText(f"RENDER  /  {fps:.0f} FPS")
            self.fps_started, self.fps_frames = now, 0
        if playing:
            self.sessions.tick(dt)
        from games.base import W, H
        surface = getattr(self, "surface", None)
        if surface is None:
            surface = self.surface = pg.Surface((W, H), depth=32)
        self.sessions.game.draw(surface)
        # Windows RGB32 matches the native 32-bit Pygame surface.
        buffer = surface.get_buffer()
        view = memoryview(buffer)
        image = QImage(view, W, H, surface.get_pitch(), QImage.Format.Format_RGB32).copy()
        del view, buffer
        self.canvas.set_image(image)

    def start_lesson(self, game=None):
        self.clear("Lesson", "Tutorial")
        self.lesson = Lesson(game, relaxed=self.settings["control_mode"] == "palm")
        self.engine.reset()
        lay = self.content("Обучение" if not game else game, "HANDPLAY / TRAINING")
        card = panel()
        c = column(card, 20, 12)
        self.lesson_progress = label("", "eyebrow")
        self.lesson_title = label("", "heading")
        self.lesson_text = label("", "muted", True)
        self.lesson_art = LessonArt()
        self.lesson_preview = QLabel("Включите камеру для проверки кисти")
        self.lesson_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lesson_preview.setMinimumSize(180, 130)
        self.lesson_preview.setMaximumHeight(240)
        self.lesson_preview.setWordWrap(True)
        self.lesson_preview.setStyleSheet("background:#18191b; border:1px solid #404146; border-radius:6px;")
        self.lesson_status = label("", "muted", True)
        c.addWidget(self.lesson_progress)
        c.addWidget(self.lesson_title)
        c.addWidget(self.lesson_text)
        visuals = row()
        visuals.addWidget(self.lesson_art, 1)
        visuals.addWidget(self.lesson_preview, 1)
        c.addLayout(visuals)
        c.addWidget(self.lesson_status)
        self.next_lesson = button("Далее", self.advance_lesson, True)
        actions = row()
        actions.addWidget(self.next_lesson)
        actions.addWidget(button("Пропустить", self.skip_lesson))
        actions.addStretch()
        c.addLayout(actions)
        lay.addWidget(card)
        lay.addStretch()
        self.update_lesson_ui()

    def update_lesson_ui(self):
        if self.page != "Lesson" or not self.lesson:
            return
        step = self.lesson.step
        self.lesson_progress.setText(f"ШАГ {self.lesson.index+1} / {len(self.lesson.steps)}")
        self.lesson_title.setText(step[0])
        self.lesson_text.setText(step[1])
        self.lesson_art.set_mode(step[2])
        target = step[3]
        self.next_lesson.setText("Завершить" if self.lesson.index == len(self.lesson.steps)-1 else
                                 "Включить камеру" if target is None and step[2] == "camera" and not self.camera_active else "Далее")
        self.next_lesson.setEnabled(target is None or self.lesson.ready)
        self.lesson_status.setText("✓  Жест распознан" if self.lesson.ready else
                                  "Выполните жест перед камерой" if target is not None else "Готово к продолжению")

    def advance_lesson(self):
        if not self.lesson:
            return
        target = self.lesson.step[3]
        if target is not None and not self.lesson.ready:
            return
        if self.lesson.step[2] == "camera" and not self.camera_active:
            if not self.worker:
                self.start_camera()
            return
        game = self.lesson.game
        if self.lesson.advance():
            self.store.complete(game or "GENERAL")
            if not game:
                self.settings["tutorial_done"] = True
                self.store.save_settings({"tutorial_done": True})
            if game:
                self.start_game(game)
            else:
                self.navigate("Home")
        else:
            self.engine.reset()
            self.update_lesson_ui()

    def skip_lesson(self):
        if not self.lesson:
            return
        if not self.lesson.game:
            self.settings["tutorial_done"] = True
            self.store.save_settings({"tutorial_done": True})
            self.navigate("Home")
        else:
            self.navigate("Games")

    def closeEvent(self, event):
        self.timer.stop()
        if self.worker:
            self.restart_camera = False
            self.worker.stop()
            # A capture backend may be inside a blocking read.
            if not self.worker.wait(5000):
                event.ignore()
                self.timer.start(16)
                self.camera_label.setText("●  Ожидание остановки камеры")
                return
        self.sessions.stop()
        self.store.close()
        pg.mixer.quit()
        event.accept()
