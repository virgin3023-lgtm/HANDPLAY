STYLE = """
QWidget { background: #0d1117; color: #e6edf3; font-family: 'DejaVu Sans'; font-size: 13px; }
QMainWindow { background: #0d1117; }
QFrame#sidebar { background: #111820; border-right: 1px solid #252e38; }
QFrame#panel { background: #151c24; border: 1px solid #303a46; border-radius: 14px; }
QFrame#card { background: #151c24; border: 1px solid #303a46; border-radius: 12px; }
QFrame#card:hover { border-color: #566576; }
QLabel { background: transparent; }
QLabel#brand { font-size: 24px; font-weight: 800; color: #f0f3f6; letter-spacing: .5px; }
QLabel#title { font-size: 32px; font-weight: 720; color: #f0f3f6; }
QLabel#heading { font-size: 19px; font-weight: 700; color: #e6edf3; }
QLabel#eyebrow { color: #9ac7b4; font-size: 10px; font-weight: 700; letter-spacing: 1.4px; }
QLabel#muted { color: #a0acb9; }
QPushButton { background: #202a35; border: 1px solid #35414e; border-radius: 8px; padding: 10px 14px; font-weight: 600; }
QPushButton:hover, QPushButton[handHover="true"] { background: #2a3744; border-color: #9ac7b4; }
QPushButton:pressed { background: #19232d; }
QPushButton:disabled { color: #66717e; background: #18212a; }
QPushButton#primary { background: #a5d6c1; color: #13231c; border: 1px solid #a5d6c1; font-weight: 750; }
QPushButton#primary:hover, QPushButton#primary[handHover="true"] { background: #bee6d4; }
QPushButton#nav { background: transparent; border: 1px solid transparent; text-align: left; padding: 11px 12px; color: #aab5c0; }
QPushButton#nav:checked { background: #20332c; color: #b7e5d0; border-color: #354d42; }
QComboBox, QSpinBox { background: #171f28; border: 1px solid #36424f; border-radius: 7px; padding: 8px; }
QComboBox QAbstractItemView { background: #171f28; selection-background-color: #354d42; }
QSlider::groove:horizontal { height: 5px; background: #36424f; border-radius: 3px; }
QSlider::handle:horizontal { background: #a5d6c1; width: 16px; margin: -6px 0; border-radius: 8px; }
QCheckBox { spacing: 10px; }
QScrollArea { border: none; background: transparent; }
"""
