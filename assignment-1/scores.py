from collections import Counter
from statistics import mean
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
URL = "https://www.kaggle.com/api/v1/datasets/download/uciml/student-alcohol-consumption"


def download(filename):
    with urlopen(URL, timeout=45) as response:
        archive = io.BytesIO(response.read())
    with ZipFile(archive) as dataset:
        return dataset.read(filename).decode("utf-8-sig")


def chart(values, label):
    counts = Counter(min(int(v // 10), 9) for v in values)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="660" height="440" '
           'font-family="Arial" fill="#17304a">',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="24" y="34" font-size="22">{label} (%)</text>',
           f'<text x="24" y="64">{len(values)} students | Mean {mean(values):.2f}% | Students per score range</text>']
    for i in range(10):
        y = 86 + i * 34
        interval = f"{10*i} to &lt;{10*i+10}" if i < 9 else "90 to 100"
        width = 460 * counts[i] / max(counts.values())
        svg.extend([
            f'<text x="24" y="{y+17}">{interval}</text>',
            f'<rect x="124" y="{y}" width="{width}" height="22" fill="#107777"/>',
            f'<text x="{134+width}" y="{y+17}">{counts[i]}</text>'])
    return "\n".join(svg + ["</svg>"])


def refresh(args):
    rows = csv.DictReader(io.StringIO(download("student-por.csv")))
    values = [int(row["G3"]) * 5 for row in rows]
    if not values or not all(0 <= value <= 100 for value in values):
        raise ValueError("Expected grades between 0 and 20")
    svg = chart(values, "Portuguese final grades")
    with closing(sqlite3.connect(HERE / "scores.db")) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS scores(percent INTEGER NOT NULL)")
        db.execute("DELETE FROM scores")
        db.executemany("INSERT INTO scores VALUES (?)", ((v,) for v in values))
    for name, content in [
        ("scores.svg", svg),
        ("scores.html", '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="30">'
                        '<title>Student scores</title>' + svg),
    ]:
        temp = HERE / (name + ".tmp")
        temp.write_text(content, encoding="utf-8")
        temp.replace(HERE / name)
    print(f"{len(values)} students | Mean {mean(values)/5:.2f}/20 ({mean(values):.2f}%)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", type=int, metavar="SECONDS", help="Periodically download updates")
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
