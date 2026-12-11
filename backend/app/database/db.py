import re
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from app.database.seed_data import ARTICLES
from app.domain import Article
from app.telemetry import timed


def matches(email, keywords):
    words = ' ' + ' '.join(re.findall(r'[a-z0-9]+', email.lower())) + ' '
    return sum(1 + len(term.split()) for term in keywords.split('|') if f' {term} ' in words)


class Store:
    def __init__(self, path):
        self.path = Path(path)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        return db

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS knowledge_articles (id INTEGER PRIMARY KEY, category TEXT NOT NULL, title TEXT NOT NULL, resolution TEXT NOT NULL, keywords TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS cases (id TEXT PRIMARY KEY, article_id INTEGER NOT NULL REFERENCES knowledge_articles(id), decision TEXT CHECK(decision IN (\'approved\',\'escalated\')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
            db.executemany('INSERT OR IGNORE INTO knowledge_articles VALUES (?,?,?,?,?)', ARTICLES)

    def health(self):
        with closing(self.connect()) as db:
            if db.execute('SELECT id FROM knowledge_articles LIMIT 1').fetchone() is None:
                raise sqlite3.DatabaseError('No articles')

    def search(self, category, email):
        with timed('db.query', operation_name='article_search'), closing(self.connect()) as db:
            rows = db.execute('SELECT * FROM knowledge_articles WHERE category=? ORDER BY id', (category,)).fetchall()
        articles = [Article(**dict(r)) for r in rows]
        return sorted(articles, key=lambda a: matches(email, a.keywords), reverse=True)[:3]

    def record(self, article_id):
        case_id = str(uuid4())
        with timed('db.query', operation_name='record_case'), closing(self.connect()) as db, db:
            db.execute('INSERT INTO cases (id,article_id) VALUES (?,?)', (case_id, article_id))
        return case_id

    def decide(self, case_id, decision):
        with timed('db.query', operation_name='decision'), closing(self.connect()) as db, db:
            updated = db.execute('UPDATE cases SET decision=? WHERE id=? AND (decision IS NULL OR decision=?)', (decision, case_id, decision))
            if not updated.rowcount:
                if not db.execute('SELECT id FROM cases WHERE id=?', (case_id,)).fetchone():
                    raise KeyError(case_id)
                raise ValueError('Decision already recorded')
