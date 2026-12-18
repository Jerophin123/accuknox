import json
import argparse
import csv
import io
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

HERE = Path(__file__).resolve().parent
URL = "https://www.kaggle.com/api/v1/datasets/download/jealousleopard/goodreadsbooks"


def download(filename):
    with urlopen(URL, timeout=45) as response:
        archive = io.BytesIO(response.read())
    with ZipFile(archive) as dataset:
        return dataset.read(filename).decode("utf-8-sig")


def kaggle_books():
    rows = csv.DictReader(io.StringIO(download("books.csv")))
    for row in rows:
        if None in row:
            # A few author names contain an unquoted comma. Date is second from last.
            fields = list(row.values())[:-1] + row[None]
            row["authors"] = ",".join(fields[2:-9])
            row["publication_date"] = fields[-2]
        yield (row["bookID"], row["title"], row["authors"],
               int(row["publication_date"].rsplit("/", 1)[-1]))


def open_library():
    url = ("https://openlibrary.org/search.json?q=python&limit=5"
           "&fields=key,title,author_name,first_publish_year")
    with urlopen(url, timeout=30) as response:
        for book in json.load(response)["docs"]:
            yield (book["key"], book["title"], ", ".join(book.get("author_name") or ["Unknown"]),
                   book.get("first_publish_year"))


def refresh(args):
    rows = list(open_library() if args.open_library else kaggle_books())
    if not rows:
        raise ValueError("Empty book collection")
    with closing(sqlite3.connect(HERE / "books.db")) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS books(
            id TEXT PRIMARY KEY, title TEXT NOT NULL, author TEXT, year INTEGER)""")
        db.execute("DELETE FROM books")
        db.executemany("INSERT INTO books VALUES (?,?,?,?)", rows)
        print(f"Stored {len(rows)} books. Showing up to ten:")
        for row in db.execute("SELECT title,author,year FROM books ORDER BY id LIMIT 10"):
            print(" | ".join(map(str, row)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", type=int, metavar="SECONDS", help="Periodically download updates")
    parser.add_argument("--open-library", action="store_true", help="Use the live JSON API instead of Kaggle")
    args = parser.parse_args()
    if args.watch is not None and args.watch <= 0:
        parser.error("Refresh interval must be positive")
    try:
        while True:
            try:
                refresh(args)
                print("Refreshed", datetime.now(timezone.utc).isoformat(timespec="seconds"), flush=True)
            except (OSError, BadZipFile, ValueError, KeyError, csv.Error, sqlite3.Error) as error:
                if not args.watch:
                    raise SystemExit(f"Refresh failed: {error}") from error
                print(f"Refresh failed: {error}. Retrying next cycle.", flush=True)
            if not args.watch:
                break
            time.sleep(args.watch)
    except KeyboardInterrupt:
        print("Refresh stopped.")
