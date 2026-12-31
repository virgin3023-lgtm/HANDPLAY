STYLE = """
QWidget { background: #f3f1eb; color: #202a27; font-family: 'DejaVu Sans'; font-size: 13px; }
QMainWindow { background: #f3f1eb; }
QFrame#sidebar { background: #17241f; border-right: 1px solid #26352e; }
QFrame#sidebar QLabel { color: #dce5df; }
QFrame#sidebar QLabel#eyebrow { color: #9ac7b4; }
QFrame#panel { background: #fffefa; border: 1px solid #deddd5; border-radius: 14px; }
QFrame#card { background: #fffefa; border: 1px solid #deddd5; border-radius: 12px; }
QFrame#card:hover { border-color: #8ca897; }
QLabel { background: transparent; }
QLabel#brand { font-size: 24px; font-weight: 800; color: #f4f4ed; letter-spacing: .5px; }
QLabel#title { font-size: 36px; font-weight: 720; color: #1d2924; }
QLabel#heading { font-size: 19px; font-weight: 700; color: #26332d; }
QLabel#eyebrow { color: #557967; font-size: 10px; font-weight: 700; letter-spacing: 1.4px; }
QLabel#muted { color: #68746d; }
QPushButton { background: #f6f5f0; border: 1px solid #d6d8d0; border-radius: 8px; padding: 10px 14px; font-weight: 600; color: #29352f; }
QPushButton:hover, QPushButton[handHover="true"] { background: #e8eee8; border-color: #6b947d; }
QPushButton:pressed { background: #dfe8df; }
QPushButton:disabled { color: #909890; background: #ecece7; }
QPushButton#primary { background: #315a46; color: #fffefa; border: 1px solid #315a46; font-weight: 750; }
QPushButton#primary:hover, QPushButton#primary[handHover="true"] { background: #426d58; }
QPushButton#nav { background: transparent; border: 1px solid transparent; text-align: left; padding: 11px 12px; color: #c1cbc4; }
QPushButton#nav:checked { background: #2a3e34; color: #d8eee0; border-color: #46604f; }
QComboBox, QSpinBox { background: #fffefa; border: 1px solid #d2d5ce; border-radius: 7px; padding: 8px; color: #26332d; }
QComboBox QAbstractItemView { background: #fffefa; selection-background-color: #dce9df; color: #26332d; }
QSlider::groove:horizontal { height: 5px; background: #d5dad3; border-radius: 3px; }
QSlider::handle:horizontal { background: #315a46; width: 16px; margin: -6px 0; border-radius: 8px; }
QCheckBox { spacing: 10px; }
QScrollArea { border: none; background: transparent; }
"""
