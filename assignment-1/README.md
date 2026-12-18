# Assignment 1

Three independent Python 3.9+ scripts using only the standard library. AI-assisted practice material. The hiring brief prohibits ChatGPT use for submissions.

Run from the repository root with internet access.

```sh
python assignment-1/books.py
python assignment-1/scores.py
python assignment-1/users.py
```

Each script downloads a public Kaggle dataset through its REST API, then replaces its own SQLite snapshot in a transaction. Databases and downloaded user records stay local.

## 1. Book retrieval

[Goodreads books](https://www.kaggle.com/datasets/jealousleopard/goodreadsbooks) provides a ZIP containing books.csv. The script stores IDs, titles, authors and publication years in books.db and prints ten rows. For the original JSON API requirement, run `python assignment-1/books.py --open-library` to fetch five books from Open Library instead. This replaces the books snapshot.

## 2. Student grades

[UCI Student Performance on Kaggle](https://www.kaggle.com/datasets/uciml/student-alcohol-consumption) provides student-por.csv. Only the Portuguese final grade G3 is retained. Multiplying by five converts the 0-20 scale to a percentage. The script writes scores.db and charts the number of students in each percentage range.

![Student grade distribution](scores.svg)

Original data by P. Cortez, [UCI Student Performance](https://doi.org/10.24432/C5TG7T), CC BY 4.0.

## 3. CSV import

[Chess games](https://www.kaggle.com/datasets/datasnaek/chess) provides Lichess usernames and ratings. The script groups both sides by username, writes lichess_users.csv with each player's highest rating observed in these games, then imports that CSV into users.db. The dataset has no email addresses. To import a name,email CSV instead, run `python assignment-1/users.py --csv path/to/users.csv`. This replaces the users snapshot.

## Refresh

Append `--watch 3600` to any command to repeat it hourly until Ctrl+C. The scripts poll for the latest published versions. Kaggle datasets are historical snapshots and may stay unchanged. Open scores.html locally after running scores.py for a chart view that reloads every 30 seconds. Running the script without --watch performs one refresh.
