from core.events import Kind
from games.fruit import segment_hits
from games.base import W, H


GENERAL = [
    ("Добро пожаловать", "HANDPLAY превращает движения кисти в управление. Расположитесь перед камерой при хорошем освещении.", "welcome", None),
    ("Доступ к камере", "Нажмите «Включить камеру». Windows может запросить разрешение в настройках конфиденциальности.", "camera", None),
    ("Покажите кисть", "Держите ладонь перед камерой целиком, на расстоянии вытянутой руки.", "hand", "hand"),
    ("Открытая ладонь", "Раскройте пальцы и удерживайте ладонь в кадре.", "open", Kind.HAND_OPEN),
    ("Влево", "Быстро переместите кисть влево по экрану.", "left", Kind.MOVE_LEFT),
    ("Вправо", "Переместите кисть вправо по экрану.", "right", Kind.MOVE_RIGHT),
    ("Вверх", "Поднимите кисть вверх.", "up", Kind.MOVE_UP),
    ("Вниз", "Опустите кисть вниз.", "down", Kind.MOVE_DOWN),
    ("Щипок", "Соедините большой и указательный пальцы.", "pinch", Kind.PINCH),
    ("Отпустите", "Разведите пальцы и раскройте ладонь.", "open", Kind.HAND_OPEN),
]

LESSONS = {
    "FRUIT SLASH": [
        ("Траектория", "Проведите указательным пальцем через светящийся круг.", "slash", "slash"),
        ("Разрез", "Ещё раз пересеките круг быстрым движением.", "slash", "slash"),
        ("Комбо", "Пересеките оба круга одним движением.", "combo", "combo")],
    "GRAVITY LAB": [
        ("Захват", "Наведите указательный палец на круг и соедините пальцы.", "pinch", Kind.PINCH),
        ("Перемещение", "Переместите кисть вправо с зажатыми пальцами.", "right", Kind.MOVE_RIGHT),
        ("Отпускание", "Раскройте ладонь.", "open", Kind.HAND_OPEN)],
}


class Lesson:
    def __init__(self, game=None, relaxed=False):
        self.steps = LESSONS[game] if game else GENERAL
        if relaxed:
            if not game:
                self.steps = GENERAL[:3] + [
                    ("Наведение", "Расслабьте пальцы. Двигайте всей ладонью в центре кадра. Для выбора задержите указатель на кнопке на секунду.", "hand", None)]
            else:
                descriptions = {
                    "FRUIT SLASH": "Наведите ладонь на фрукт и удерживайте указатель около трети секунды.",
                    "GRAVITY LAB": "Наведите ладонь на ядро и задержите её. Перенесите ядро в правую нижнюю зону и задержите указатель.",
                }
                self.steps = [("Управление ладонью", descriptions[game], "hand", None)]
        self.game = game
        self.index = 0
        self.ready = False
        self.last = None
        self.hit = set()
        self.hit_time = -10
        self.pinched = False

    @property
    def step(self):
        return self.steps[min(self.index, len(self.steps)-1)]

    def advance(self):
        if self.index < len(self.steps):
            self.index += 1
        self.ready = False
        self.last = None
        self.hit.clear()
        self.pinched = False
        return self.index >= len(self.steps)

    def event(self, event):
        target = self.step[3]
        if target == "hand" and event.kind == Kind.HAND_DETECTED:
            self.ready = True
        elif target == "lateral" and event.kind in (Kind.MOVE_LEFT, Kind.MOVE_RIGHT):
            self.ready = True
        elif self.game == "GRAVITY LAB" and target == Kind.PINCH:
            if event.kind == Kind.PINCH and abs(event.x-.5) < .22 and abs(event.y-.5) < .28:
                self.ready = True
        elif self.game == "GRAVITY LAB" and target == Kind.MOVE_RIGHT:
            if event.kind == Kind.MOVE_RIGHT and self.pinched:
                self.ready = True
        elif isinstance(target, Kind) and event.kind == target:
            self.ready = True
        if event.kind == Kind.PINCH:
            self.pinched = True
        elif event.kind in (Kind.HAND_OPEN, Kind.HAND_CLOSED, Kind.HAND_LOST):
            self.pinched = False

    def frame(self, frame):
        target = self.step[3]
        if target not in ("slash", "combo"):
            return
        if not frame.hands:
            self.last = None
            return
        p = frame.hands[0].points[8]
        p = (p[0], p[1])
        centers = [(0.5, 0.5)] if target == "slash" else [(0.36, 0.5), (0.64, 0.5)]
        if self.last:
            a, t = self.last
            if 0 < frame.timestamp-t < .18 and ((p[0]-a[0])**2 + (p[1]-a[1])**2)**.5 / (frame.timestamp-t) > .35:
                hits = {i for i, c in enumerate(centers) if segment_hits(a, p, c, .055)}
                if target == "combo":
                    # Both targets must be crossed by the same stroke.
                    self.ready = len(hits) == 2 or (bool(hits) and bool(self.hit) and frame.timestamp-self.hit_time < .18 and len(hits | self.hit) == 2)
                    if hits:
                        if not self.hit or frame.timestamp-self.hit_time >= .6:
                            self.hit.clear()
                        self.hit |= hits
                        self.hit_time = frame.timestamp
                elif hits:
                    self.ready = True
            elif target == "combo":
                self.hit.clear()
        self.last = p, frame.timestamp
