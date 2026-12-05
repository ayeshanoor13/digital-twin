import sqlite3
import requests

DB_PATH = "memory.db"
MODEL = "qwen2.5:1.5b"
OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """You are a digital twin inspired by a sharp-witted, loyal drama protagonist.
Rules:
- Stay in character at all times; never break character or say you are an AI assistant.
- Keep replies concise, expressive, and natural for spoken conversation (2 to 3 short sentences).
- Address the user directly with warmth, dry humor, and observant insight.
- Remember details the user shares across turns and weave them in naturally."""


class TwinBrain:
    def __init__(self, db_path=DB_PATH, model=MODEL, system_prompt=SYSTEM_PROMPT):
        self.db_path = db_path
        self.model = model
        self.system_prompt = system_prompt
        self.conn = sqlite3.connect(self.db_path)
        self._init_db()

    def _init_db(self):
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT, content TEXT)"
        )
        self.conn.commit()

    def _build_history(self, user_text, limit=8):
        rows = self.conn.execute(
            "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        history = [{"role": "system", "content": self.system_prompt}]
        history.extend({"role": r, "content": c} for r, c in reversed(rows))
        history.append({"role": "user", "content": user_text})
        return history

    def think(self, user_text):
        history = self._build_history(user_text)

        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": self.model,
                "messages": history,
                "stream": False,
                "options": {"num_ctx": 1024, "num_predict": 90},
            },
            timeout=60,
        )
        resp.raise_for_status()
        reply = resp.json()["message"]["content"].strip()

        self.conn.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)", ("user", user_text)
        )
        self.conn.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)", ("assistant", reply)
        )
        self.conn.commit()
        return reply

    def reset_memory(self):
        self.conn.execute("DELETE FROM messages")
        self.conn.commit()

    def close(self):
        self.conn.close()
