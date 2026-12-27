STYLE = """
QWidget { background: #0b1018; color: #eef3fb; font-family: 'DejaVu Sans'; font-size: 13px; }
QMainWindow { background: #0b1018; }
QFrame#sidebar { background: #101722; border-right: 1px solid #202b3b; }
QFrame#panel { background: #111a26; border: 1px solid #263449; border-radius: 18px; }
QFrame#card { background: #131d2b; border: 1px solid #27384e; border-radius: 16px; }
QFrame#card:hover { border-color: #3a6470; }
QLabel { background: transparent; }
QLabel#brand { font-size: 25px; font-weight: 800; color: #f3f6fb; letter-spacing: 1px; }
QLabel#title { font-size: 34px; font-weight: 750; color: #f3f6fb; }
QLabel#heading { font-size: 20px; font-weight: 700; color: #edf5f5; }
QLabel#eyebrow { color: #64e7c1; font-size: 10px; font-weight: 800; letter-spacing: 2px; }
QLabel#muted { color: #9cacc1; }
QPushButton { background: #192638; border: 1px solid #2a3b52; border-radius: 10px; padding: 11px 15px; font-weight: 650; }
QPushButton:hover, QPushButton[handHover="true"] { background: #22364a; border-color: #55dcb8; }
QPushButton:pressed { background: #172a37; }
QPushButton:disabled { color: #667489; background: #151e2a; }
QPushButton#primary { background: #55dcb8; color: #09241e; border: 1px solid #55dcb8; font-weight: 800; }
QPushButton#primary:hover, QPushButton#primary[handHover="true"] { background: #80edcf; }
QPushButton#nav { background: transparent; border: 1px solid transparent; text-align: left; padding: 12px; color: #a7b6c8; }
QPushButton#nav:checked { background: #15362f; color: #71edc6; border-color: #245649; }
QComboBox, QSpinBox { background: #141f2d; border: 1px solid #30435a; border-radius: 8px; padding: 9px; }
QComboBox QAbstractItemView { background: #141f2d; selection-background-color: #245649; }
QSlider::groove:horizontal { height: 6px; background: #29394e; border-radius: 3px; }
QSlider::handle:horizontal { background: #55dcb8; width: 17px; margin: -6px 0; border-radius: 8px; }
QCheckBox { spacing: 10px; }
QScrollArea { border: none; background: transparent; }
"""
