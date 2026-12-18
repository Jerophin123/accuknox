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
URL = "https://www.kaggle.com/api/v1/datasets/download/datasnaek/chess"


def download(filename):
    with urlopen(URL, timeout=45) as response:
        archive = io.BytesIO(response.read())
    with ZipFile(archive) as dataset:
        return dataset.read(filename).decode("utf-8-sig")


def export_players():
    games = csv.DictReader(io.StringIO(download("games.csv")))
    players = {}
    for game in games:
        for side in ("white", "black"):
            name = game[side + "_id"].strip()
            rating = int(game[side + "_rating"])
            if name:
                players[name] = max(rating, players.get(name, 0))
    if not players:
        raise ValueError("Empty player list")
    path = HERE / "lichess_users.csv"
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["name", "peak_observed_rating"])
        writer.writerows(sorted(players.items()))
    temp.replace(path)
    return path


def refresh(args):
    path = args.csv or export_players()
    with path.open(encoding="utf-8-sig", newline="") as file, closing(
            sqlite3.connect(HERE / "users.db")) as db, db:
        reader = csv.DictReader(file)
        fields = reader.fieldnames or []
        if "name" not in fields or not {"email", "peak_observed_rating"}.intersection(fields):
            raise ValueError("Expected name and either email or peak_observed_rating")
        db.execute("""CREATE TABLE IF NOT EXISTS users(
            name TEXT NOT NULL, email TEXT UNIQUE COLLATE NOCASE, peak_observed_rating INTEGER)""")
        db.execute("DELETE FROM users")
        for row in reader:
            name = (row["name"] or "").strip()
            email = (row.get("email") or "").strip() or None
            rating = int(row["peak_observed_rating"]) if "peak_observed_rating" in fields else None
            if not name or ("email" in fields and not email):
                raise ValueError(f"Incomplete user on line {reader.line_num}")
            db.execute("INSERT INTO users VALUES (?,?,?)", (name, email, rating))
        count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if not count:
            raise ValueError("Empty users CSV")
        print(f"Imported {count} users from {path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", type=int, metavar="SECONDS", help="Periodically download updates")
    parser.add_argument("--csv", type=Path, help="Read your own name,email CSV instead of Kaggle")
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
