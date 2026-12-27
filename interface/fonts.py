from PySide6.QtGui import QFontDatabase
from core.paths import resource


def load_fonts():
    for name in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"):
        QFontDatabase.addApplicationFont(str(resource("assets/fonts") / name))
