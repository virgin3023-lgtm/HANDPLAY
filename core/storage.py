import json
import sqlite3
from pathlib import Path


DEFAULTS = {
    "camera": 0, "resolution": "1280x720", "sensitivity": 1.0,
    "smoothing": 0.55, "mirror": True, "landmarks": True,
    "volume": 0.55, "fullscreen": False, "tutorial_done": False,
    "control_mode": "palm",
    "low_power": True,
}


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, game TEXT NOT NULL,
                score INTEGER NOT NULL, seconds REAL NOT NULL, gestures INTEGER NOT NULL,
                errors INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS tutorials(name TEXT PRIMARY KEY, completed TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
        columns = {r[1] for r in self.db.execute("PRAGMA table_info(sessions)")}
        if "recognition_errors" not in columns:
            self.db.execute("ALTER TABLE sessions ADD COLUMN recognition_errors INTEGER NOT NULL DEFAULT 0")
            self.db.commit()

    def settings(self):
        result = DEFAULTS.copy()
        for key, value in self.db.execute("SELECT key,value FROM settings"):
            if key in result:
                try:
                    result[key] = json.loads(value)
                except ValueError:
                    pass
        return result

    def save_settings(self, settings):
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO settings VALUES (?,?)",
                                [(k, json.dumps(v)) for k, v in settings.items() if k in DEFAULTS])

    def session(self, game, score, seconds, gestures, errors, recognition_errors=0):
        with self.db:
            self.db.execute("INSERT INTO sessions(game,score,seconds,gestures,errors,recognition_errors) VALUES (?,?,?,?,?,?)",
                            (game, score, seconds, gestures, errors, recognition_errors))

    def recognition_errors(self):
        return self.db.execute("SELECT COALESCE(SUM(recognition_errors),0) FROM sessions").fetchone()[0]

    def complete(self, name):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO tutorials(name) VALUES (?)", (name,))

    def stats(self):
        totals = self.db.execute("SELECT COUNT(*),COALESCE(SUM(score),0),COALESCE(SUM(seconds),0),"
                                 "COALESCE(SUM(gestures),0),COALESCE(SUM(errors),0) FROM sessions").fetchone()
        best = dict(self.db.execute("SELECT game,MAX(score) FROM sessions GROUP BY game"))
        records = {game: list(self.db.execute("SELECT score,created FROM sessions WHERE game=? ORDER BY score DESC LIMIT 5", (game,)))
                   for game in best}
        tutorials = [r[0] for r in self.db.execute("SELECT name FROM tutorials")]
        return totals, best, records, tutorials

    def reset_stats(self):
        with self.db:
            self.db.execute("DELETE FROM sessions")
            self.db.execute("DELETE FROM tutorials")
        self.save_settings({"tutorial_done": False})

    def close(self):
        self.db.close()
