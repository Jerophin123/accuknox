"""Practice examples for API retrieval, visualization and CSV import."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing, contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from statistics import mean
from threading import Thread
from urllib.request import urlopen
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
BOOKS = ("https://openlibrary.org/search.json?q=python&limit=5"
         "&fields=key,title,author_name,first_publish_year")


@contextmanager
def sample_api():
    """Serve just the two fixtures on an available loopback port."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/books.json", "/scores.json"):
                self.send_error(404)
                return
            body = (HERE / self.path[1:]).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def fetch(url):
    with urlopen(url, timeout=15) as response:
        return json.load(response)


def books(db, url):
    docs = fetch(url)["docs"]
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS books (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, author TEXT, year INTEGER)""")
        for book in docs:
            authors = ", ".join(book.get("author_name") or []) or "Unknown"
            db.execute("""INSERT INTO books (id,title,author,year) VALUES (?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET title=excluded.title,
                author=excluded.author, year=excluded.year""",
                (book["key"], book["title"], authors, book.get("first_publish_year")))
    for row in db.execute("SELECT title,author,year FROM books ORDER BY title"):
        print(*row, sep=" | ")


def scores(url, output):
    students = fetch(url)
    if not students:
        raise ValueError("No student scores received")
    values = [float(student["score"]) for student in students]
    if not all(0 <= value <= 100 for value in values):
        raise ValueError("Expected scores from 0 to 100")
    average = mean(values)
    print(f"Average score = {average:.2f}")
    left = max(120, 10 * max(len(s["name"]) for s in students) + 24)
    height = 90 + 44 * len(values)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{left+470}" height="{height}" font-family="Arial" fill="#18324a">',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="20" y="32" font-size="20">Test scores out of 100   |   Mean {average:.2f}</text>']
    for i, (student, value) in enumerate(zip(students, values)):
        y = 56 + 44 * i
        svg.extend([
            f'<text x="16" y="{y+19}">{escape(student["name"])}</text>',
            f'<rect x="{left}" y="{y}" width="400" height="26" fill="#e7eff4"/>',
            f'<rect x="{left}" y="{y}" width="{4*value}" height="26" fill="#107777"/>',
            f'<text x="{left+410}" y="{y+19}">{value:g}</text>'])
    output.write_text("\n".join(svg + ["</svg>"]), encoding="utf-8")
    return average


def import_users(db, path):
    with path.open(encoding="utf-8-sig", newline="") as file, db:
        reader = csv.DictReader(file)
        if not {"name", "email"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV requires name and email headers")
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            name TEXT NOT NULL, email TEXT PRIMARY KEY COLLATE NOCASE)""")
        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip()
            if not name or not email:
                raise ValueError(f"Missing name or email at line {reader.line_num}")
            db.execute("""INSERT INTO users (name,email) VALUES (?,?)
                ON CONFLICT(email) DO UPDATE SET name=excluded.name""", (name, email))
    print("Stored users =", db.execute("SELECT COUNT(*) FROM users").fetchone()[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-books", action="store_true")
    parser.add_argument("--scores-url")
    parser.add_argument("--csv", type=Path, default=HERE / "users.csv")
    args = parser.parse_args()
    database = "live.db" if args.live_books else "sample.db"
    with sample_api() as api, closing(sqlite3.connect(HERE / database)) as db:
        books(db, BOOKS if args.live_books else api + "/books.json")
        scores(args.scores_url or api + "/scores.json", HERE / "scores.svg")
        import_users(db, args.csv)
