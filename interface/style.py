STYLE = """
QWidget { background: #101412; color: #e8eee8; font-family: 'DejaVu Sans'; font-size: 13px; }
QMainWindow { background: #101412; }
QFrame#topbar { background: #151b18; border-bottom: 1px solid #29342e; }
QFrame#panel { background: #171e1a; border: 1px solid #2b3730; border-radius: 12px; }
QFrame#hero { background: #19231e; border: 1px solid #34463a; border-radius: 14px; }
QFrame#card { background: #171d1a; border: 1px solid #2b3530; border-radius: 11px; }
QFrame#card:hover { background: #1c2520; border-color: #9cbd56; }
QLabel { background: transparent; }
QLabel#brand { font-size: 23px; font-weight: 850; color: #f1f3eb; letter-spacing: 1px; }
QLabel#title { font-size: 34px; font-weight: 760; color: #f0f3ed; }
QLabel#heroTitle { font-size: 32px; font-weight: 780; color: #f3f5ef; }
QLabel#heading { font-size: 19px; font-weight: 720; color: #e9eee7; }
QLabel#sectionTitle { font-size: 19px; font-weight: 760; color: #e8eee8; letter-spacing: .5px; }
QLabel#eyebrow { color: #a9bf72; font-size: 10px; font-weight: 750; letter-spacing: 1.5px; }
QLabel#muted { color: #a0aaa2; }
QLabel#heroCopy { color: #bdc7be; font-size: 14px; }
QPushButton { background: #202823; border: 1px solid #354239; border-radius: 7px; padding: 9px 12px; font-weight: 650; color: #e2e9e1; }
QPushButton:hover, QPushButton[handHover="true"] { background: #2a362e; border-color: #a6c85a; color: #f6f8f2; }
QPushButton:pressed { background: #344333; }
QPushButton:disabled { color: #758078; background: #1b211d; }
QPushButton#primary { background: #a5c85a; color: #172013; border: 1px solid #a5c85a; font-weight: 800; }
QPushButton#primary:hover, QPushButton#primary[handHover="true"] { background: #b6d66b; border-color: #b6d66b; }
QPushButton#cameraAction { background: #2d3b31; border-color: #536946; color: #d7ed9f; }
QPushButton#nav { background: transparent; border: 1px solid transparent; padding: 8px 12px; color: #aab4ac; }
QPushButton#nav:hover { color: #f0f3ed; background: #202722; }
QPushButton#nav:checked { background: #2a352d; color: #d0e990; border-color: #3a4939; }
QComboBox, QSpinBox { background: #171d1a; border: 1px solid #354139; border-radius: 7px; padding: 8px; color: #e5ebe5; }
QComboBox QAbstractItemView { background: #171d1a; selection-background-color: #344333; color: #e5ebe5; }
QSlider::groove:horizontal { height: 5px; background: #303a33; border-radius: 3px; }
QSlider::handle:horizontal { background: #a5c85a; width: 16px; margin: -6px 0; border-radius: 8px; }
QCheckBox { spacing: 10px; }
QScrollArea { border: none; background: transparent; }
"""
