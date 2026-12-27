import argparse
import sys

from PySide6.QtWidgets import QApplication
from interface.window import Window


def main():
    parser = argparse.ArgumentParser(description="HANDPLAY — Play Beyond Touch")
    parser.add_argument("--replay", help="JSON file with recorded hand coordinates for camera-free testing")
    parser.add_argument("--self-test", metavar="REPORT", help="Run packaged runtime checks and write a JSON report")
    args = parser.parse_args()
    if args.self_test:
        from core.selftest import run
        return run(args.self_test)
    app = QApplication(sys.argv[:1])
    app.setApplicationName("HANDPLAY")
    window = Window(replay=args.replay)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
