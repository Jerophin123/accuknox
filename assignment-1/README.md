# Assignment 1 · Python and SQLite

Three independent scripts retrieve books, visualize student grades, and import users from CSV. Each script saves its results in this folder.

## Quick start

Use Python 3.9 or later with internet access for the public downloads. All three scripts use the Python standard library.

From the repository root, run any of these commands.

```sh
python assignment-1/books.py
python assignment-1/scores.py
python assignment-1/users.py
```

If your terminal is already in `assignment-1`, omit the folder prefix. For example, run `python scores.py`.

| Script | Local outputs | Result from the verified Kaggle run |
| --- | --- | --- |
| [books.py](books.py) | `books.db` | 11,127 books |
| [scores.py](scores.py) | `scores.db`, `scores.svg`, `scores.html` | 649 students, mean 59.53% |
| [users.py](users.py) | `lichess_users.csv`, `users.db` | 15,635 distinct usernames |

Each successful run replaces the corresponding SQLite table. If an import fails during a transaction, SQLite rolls back the changes. The databases and generated user CSV stay local.

## 1. Retrieve and store books

The default command downloads [Goodreads Books](https://www.kaggle.com/datasets/jealousleopard/goodreadsbooks) as a ZIP archive, reads `books.csv`, and stores each book's ID, title, author and publication year. It prints up to ten rows from SQLite.

For the assignment's JSON REST API task, use Open Library. This replaces the Goodreads table with five results for the search term `python`.

```sh
python assignment-1/books.py --open-library
```

## 2. Calculate and visualize student grades

The script reads the Portuguese course file `student-por.csv` from [UCI's dataset on Kaggle](https://www.kaggle.com/datasets/uciml/student-alcohol-consumption). It multiplies each final grade (`G3`, out of 20) by five to get a percentage. The mean includes every student, including those with a zero grade.

Open `scores.html` in a browser after running the script. Each bar counts students in a percentage range. The last range includes 100%.

![Distribution of Portuguese final grades by percentage range](scores.svg)

Source credit goes to P. Cortez, [UCI Student Performance](https://doi.org/10.24432/C5TG7T), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## 3. Import users from CSV

The default command reads both players in each game from [Lichess games on Kaggle](https://www.kaggle.com/datasets/datasnaek/chess). It writes one row per username with the highest rating observed in those games, then imports the CSV into SQLite. Email addresses are unavailable in this dataset.

To import a local UTF-8 file with names and emails, save it as `users.csv` in the assignment folder. Use a header and a unique email address for each user.

```csv
name,email
Asha Rao,asha@example.com
Ravi Kumar,ravi@example.com
```

```sh
python assignment-1/users.py --csv assignment-1/users.csv
```

This command works offline and replaces the Lichess rows in `users.db`.

## Automatic refresh

Add `--watch 3600` to any command to run it immediately and repeat every hour. Press **Ctrl+C** to stop.

```sh
python assignment-1/scores.py --watch 3600
```

The browser reloads `scores.html` every 30 seconds. Only the Python script downloads data. Kaggle publishes snapshots, so repeated downloads can return identical results.

> This repository contains AI-assisted practice material. The hiring brief prohibits ChatGPT use for submissions.
