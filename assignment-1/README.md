# Assignment 1

AI-assisted practice examples for tasks 1-3. The hiring brief prohibits ChatGPT use for submissions.

Run from the repository root with Python 3.9 or newer. No extra packages are needed.

```sh
python assignment-1/data_processing.py
python assignment-1/data_processing.py --live-books
```

The first command serves sample JSON on localhost and writes sample.db. The second fetches five books from Open Library and uses live.db. Both display stored books, compute the mean score, write scores.svg, and import users.csv into SQLite. Repeat imports update records by book ID or email.

Use --scores-url with a JSON array of objects containing name and score (0-100). Use --csv with a UTF-8 file containing name and email columns.

The sample mean is 86.00 across four students. The CSV contains two users.

![Student test scores](scores.svg)
