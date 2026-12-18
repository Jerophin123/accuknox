# AccuKnox | Python and SQLite

[Assignment 1](assignment-1/README.md) covers REST API retrieval, grade analysis and CSV import. The three scripts run independently with Python 3.9 or newer and use only the standard library.

See the [assignment PDF](./Jerophin_D%20R_AccuKnox_Assignment.pdf) for the responses to **Assignment 2** (AI skills, chatbot architecture and vector databases) and **Assignment 3** (the JTrac project and its engineering challenges).

## Run the three tasks

From the repository root, run these commands with an internet connection.

```sh
python assignment-1/books.py --open-library
python assignment-1/scores.py
python assignment-1/users.py
```

| Task | Input | Where to check the result |
| --- | --- | --- |
| [1. Retrieve books](assignment-1/books.py) | Open Library JSON | The terminal shows titles, authors and years read back from `assignment-1/books.db`. |
| [2. Analyze scores](assignment-1/scores.py) | Portuguese final grades from Kaggle | The terminal shows the mean. Open `assignment-1/scores.html` for the chart. |
| [3. Import users](assignment-1/users.py) | Lichess usernames and ratings from Kaggle | The script writes `assignment-1/lichess_users.csv`, imports it into `assignment-1/users.db` and prints the row count. |

Run `python assignment-1/books.py` without the flag to use the larger Goodreads dataset. Each successful run replaces that task's SQLite table. The [assignment guide](assignment-1/README.md) includes sources, refresh options and an example for importing a local CSV with names and email addresses.

## Student grade distribution

The sample run included 649 students. The mean was 11.91 out of 20 (59.53%). Each bar counts students in a grade range.

![Distribution of Portuguese course grades](assignment-1/scores.svg)

Data from [P. Cortez, Student Performance](https://doi.org/10.24432/C5TG7T), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Grades were converted to percentages and grouped into intervals.
